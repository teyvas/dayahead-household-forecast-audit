"""
Reproduce the literature search of the review preprint
"How Day-Ahead Household Load Forecasts Are Evaluated" (search run 23 Nov 2026).

What it does
  1. Runs the frozen queries on OpenAlex, Semantic Scholar and arXiv
     (exactly the strings in 01_search_protocol.md, section 4.3).
  2. Applies the title rule to Semantic Scholar (its API searches title+abstract only).
  3. Merges and de-duplicates (protocol section 6): same DOI, same arXiv ID,
     or same normalised title with publication years at most 1 apart.
  4. Writes the screening sheet (CSV), a RIS file for Zotero and a JSON summary
     with the PRISMA identification counts and the seed check.

Usage
  pip install requests
  python run_search.py                    # writes into ./output/
  python run_search.py --abstracts        # also adds an 'abstract' column (from OpenAlex)
  python run_search.py --email you@uni.kg # polite contact for the APIs (optional)
  python run_search.py --openalex-key KEY # optional; a free key raises OpenAlex limits

Notes
  * OpenAlex without a key shares a small daily budget per IP address; the full run
    needs about 15 search requests there. If you see HTTP 429, wait and rerun.
  * Databases change every day: expect small differences from the 23 Nov 2026 counts.
    Compare by DOI / OpenAlex ID, not by rec_id (rec_id ordering can differ slightly).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
import time
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    import requests
except ImportError:  # allows the offline tests to import this module
    requests = None

# ----------------------------------------------------------------------------
# Frozen search strings (protocol v1.0, 23 Nov 2026)
# ----------------------------------------------------------------------------
YEARS = (2014, 2026)

OA_A = ('(household OR residential OR domestic OR dwelling OR "smart meter" OR "smart metering" '
        'OR "individual home" OR "single home" OR "single-family")')
OA_B = ('(load OR "electricity consumption" OR "electricity demand" OR "electricity use" '
        'OR "electric load" OR "power consumption" OR "energy consumption" OR "energy demand")')
OA_C = '(forecast OR predict OR prediction)'
OA_TITLE = f'({OA_A} AND {OA_C}) NOT "predictive control"'
OA_TITLE_ABSTRACT = OA_B
OA_FILTER = (f"publication_year:{YEARS[0]}-{YEARS[1]},language:en,"
             "type:article|conference-paper|preprint|book-chapter|review")

S2_QUERY = ('(household* | residential | domestic | dwelling* | "smart meter" | "smart meters" | '
            '"smart metering" | "individual home" | "individual homes" | "single home" | "single-family") + '
            '(load* | "electricity consumption" | "electricity demand" | "electricity use" | "electric load" | '
            '"power consumption" | "energy consumption" | "energy demand") + (forecast* | predict*) '
            '-"predictive control"')

# Title rule applied to Semantic Scholar results (mirrors the OpenAlex search.title block)
TITLE_A = re.compile(r"\bhouseholds?\b|\bresidential\b|\bdomestic\b|\bdwellings?\b|\bsmart[- ]?meter(s|ing)?\b"
                     r"|\bindividual homes?\b|\bsingle homes?\b|\bsingle[- ]family\b", re.I)
TITLE_C = re.compile(r"\bforecast\w*|\bpredict\w*", re.I)
TITLE_NOT = re.compile(r"predictive control", re.I)

AX_A = ["household", "households", "residential", "domestic", "dwelling", "dwellings", "smart meter",
        "smart meters", "smart metering", "individual home", "individual homes", "single home", "single-family"]
AX_C = ["forecast", "forecasting", "forecasts", "forecasted", "prediction", "predictions", "predicting",
        "predict", "predictive"]
AX_B = ["load", "loads", "electricity consumption", "electricity demand", "electricity use", "electric load",
        "power consumption", "energy consumption", "energy demand"]


def _ax_block(field: str, terms: list[str]) -> str:
    parts = [f'{field}:"{t}"' if (" " in t or "-" in t) else f"{field}:{t}" for t in terms]
    return "(" + " OR ".join(parts) + ")"


AX_QUERY = (f'({_ax_block("ti", AX_A)} AND {_ax_block("ti", AX_C)} AND {_ax_block("abs", AX_B)} '
            f'ANDNOT ti:"predictive control") AND submittedDate:[201401010000 TO 202612312359]')

SEEDS_DOI = ["10.1145/2602044.2602082", "10.1016/j.omega.2014.08.008", "10.1109/TSG.2016.2527820",
             "10.1371/journal.pone.0174098", "10.1109/TSG.2017.2686012", "10.1109/TSG.2017.2753802",
             "10.1016/j.ijforecast.2018.10.007", "10.1016/j.enbuild.2021.111200", "10.3390/app12199844",
             "10.1016/j.apenergy.2024.125168", "10.1109/ACCESS.2025.3648056"]
SEEDS_ARXIV = ["1404.0200", "2501.05000"]

SHEET_COLUMNS = ["rec_id", "found_in", "title", "year", "type", "venue", "doi", "all_dois", "check_merge",
                 "arxiv", "openalex", "s2", "url", "ta_decision", "ta_reason", "ta_note",
                 "ft_decision", "ft_reason", "ft_note"]


# ----------------------------------------------------------------------------
# Normalisation helpers (identical to the browser run)
# ----------------------------------------------------------------------------
def norm_doi(d: str | None) -> str:
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", (d or "").lower()).strip()


def norm_arxiv(a: str | None) -> str:
    a = (a or "").lower().strip()
    a = re.sub(r"^arxiv:", "", a)
    return re.sub(r"v\d+$", "", a)


def norm_title(t: str | None) -> str:
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]", "", t.lower())


def clean(s: str | None) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[\t\r\n]+", " ", s or "")).strip()


def passes_title_rule(title: str) -> bool:
    return bool(title) and bool(TITLE_A.search(title)) and bool(TITLE_C.search(title)) \
        and not TITLE_NOT.search(title)


# ----------------------------------------------------------------------------
# Fetchers
# ----------------------------------------------------------------------------
def _get(url: str, params: dict, headers: dict | None = None, tries: int = 8, pause: float = 4.0):
    for _ in range(tries):
        r = requests.get(url, params=params, headers=headers, timeout=60)
        if r.status_code == 200:
            return r
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(pause)
            continue
        raise RuntimeError(f"{url} -> HTTP {r.status_code}: {r.text[:300]}")
    raise RuntimeError(f"{url}: gave up after {tries} tries")


def fetch_openalex(email: str | None, key: str | None, abstracts: bool) -> list[dict]:
    select = "id,doi,title,publication_year,type,primary_location,ids"
    if abstracts:
        select += ",abstract_inverted_index"
    params = {"search.title": OA_TITLE, "search.title_and_abstract": OA_TITLE_ABSTRACT,
              "filter": OA_FILTER, "per-page": 200, "select": select}
    if email:
        params["mailto"] = email
    if key:
        params["api_key"] = key
    out, page = [], 1
    while True:
        params["page"] = page
        j = _get("https://api.openalex.org/works", params).json()
        out.extend(j["results"])
        if page * 200 >= j["meta"]["count"] or not j["results"]:
            break
        page += 1
        time.sleep(1.5)  # boolean queries are limited to 1 request/second without a key
    return out


def fetch_semantic_scholar() -> tuple[int, list[dict]]:
    params = {"query": S2_QUERY, "fields": "title,year,externalIds,publicationTypes,venue",
              "year": f"{YEARS[0]}-{YEARS[1]}"}
    out, token, total = [], None, None
    while True:
        p = dict(params)
        if token:
            p["token"] = token
        j = _get("https://api.semanticscholar.org/graph/v1/paper/search/bulk", p, pause=5.0).json()
        total = j.get("total", total)
        out.extend(j.get("data") or [])
        token = j.get("token")
        if not token:
            break
        time.sleep(1.5)
    return total, out


ATOM = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom",
        "os": "http://a9.com/-/spec/opensearch/1.1/"}


def parse_arxiv(xml_text: str) -> list[dict]:
    root = ET.fromstring(xml_text)
    rows = []
    for e in root.findall("a:entry", ATOM):
        aid = norm_arxiv(e.find("a:id", ATOM).text.split("/abs/")[1])
        doi_el = e.find("arxiv:doi", ATOM)
        rows.append({"id": aid, "doi": norm_doi(doi_el.text if doi_el is not None else ""),
                     "year": int(e.find("a:published", ATOM).text[:4]),
                     "title": clean(e.find("a:title", ATOM).text),
                     "abstract": clean(e.find("a:summary", ATOM).text)})
    return rows


def fetch_arxiv() -> list[dict]:
    r = _get("http://export.arxiv.org/api/query", {"search_query": AX_QUERY, "max_results": 500})
    return parse_arxiv(r.text)


# ----------------------------------------------------------------------------
# Merge and de-duplicate (protocol section 6)
# ----------------------------------------------------------------------------
def invert_abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    pos = {}
    for word, idxs in inv.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def to_records(oa: list[dict], s2_kept: list[dict], ax: list[dict]) -> list[dict]:
    recs = []
    for w in oa:
        pl = w.get("primary_location") or {}
        lp = pl.get("landing_page_url") or ""
        m = re.search(r"arxiv\.org/abs/([0-9.]+)", lp)
        recs.append({"src": "OpenAlex", "id": w["id"].replace("https://openalex.org/", ""),
                     "doi": norm_doi(w.get("doi")), "arxiv": norm_arxiv(m.group(1) if m else ""),
                     "year": int(w.get("publication_year") or 0), "type": w.get("type") or "",
                     "title": clean(w.get("title")),
                     "venue": clean((pl.get("source") or {}).get("display_name")),
                     "abstract": invert_abstract(w.get("abstract_inverted_index"))})
    for p in s2_kept:
        ext = p.get("externalIds") or {}
        recs.append({"src": "SemanticScholar", "id": p["paperId"], "doi": norm_doi(ext.get("DOI")),
                     "arxiv": norm_arxiv(ext.get("ArXiv")), "year": int(p.get("year") or 0),
                     "type": ";".join(p.get("publicationTypes") or []), "title": clean(p.get("title")),
                     "venue": clean(p.get("venue")), "abstract": ""})
    for a in ax:
        recs.append({"src": "arXiv", "id": a["id"], "doi": a["doi"], "arxiv": a["id"], "year": a["year"],
                     "type": "preprint", "title": a["title"], "venue": "arXiv",
                     "abstract": a.get("abstract", "")})
    return recs


def deduplicate(recs: list[dict]) -> tuple[list[dict], dict]:
    parent = list(range(len(recs)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a, b) -> bool:
        a, b = find(a), find(b)
        if a == b:
            return False
        parent[max(a, b)] = min(a, b)
        return True

    merges = {"doi": 0, "arxiv": 0, "title": 0}
    for key in ("doi", "arxiv"):
        groups: dict[str, list[int]] = {}
        for i, r in enumerate(recs):
            if r[key]:
                groups.setdefault(r[key], []).append(i)
        for ix in groups.values():
            for j in ix[1:]:
                merges[key] += union(ix[0], j)
    tgroups: dict[str, list[int]] = {}
    for i, r in enumerate(recs):
        t = norm_title(r["title"])
        if len(t) >= 20:
            tgroups.setdefault(t, []).append(i)
    for ix in tgroups.values():
        for a in range(len(ix)):
            for b in range(a + 1, len(ix)):
                if abs(recs[ix[a]]["year"] - recs[ix[b]]["year"]) <= 1:
                    merges["title"] += union(ix[a], ix[b])

    clusters: dict[int, list[dict]] = {}
    for i, r in enumerate(recs):
        clusters.setdefault(find(i), []).append(r)
    prio = {"OpenAlex": 0, "SemanticScholar": 1, "arXiv": 2}
    unique = []
    for g in clusters.values():
        g = sorted(g, key=lambda r: prio[r["src"]])  # stable
        rep = g[0]

        def ids(src):
            return "|".join(r["id"] for r in g if r["src"] == src)

        dois = list(dict.fromkeys(r["doi"] for r in g if r["doi"]))
        arx = list(dict.fromkeys(r["arxiv"] for r in g if r["arxiv"]))
        unique.append({
            "found_in": "+".join(dict.fromkeys(r["src"] for r in g)),
            "title": rep["title"], "year": rep["year"], "type": rep["type"], "venue": rep["venue"],
            "doi": rep["doi"] or (dois[0] if dois else ""), "all_dois": "|".join(dois),
            "check_merge": "yes" if len(dois) > 1 else "", "arxiv": "|".join(arx),
            "openalex": ids("OpenAlex"), "s2": ids("SemanticScholar"),
            "abstract": next((r["abstract"] for r in g if r["abstract"]), ""),
        })
    unique.sort(key=lambda u: (-u["year"], u["title"].casefold()))
    for k, u in enumerate(unique, 1):
        u["rec_id"] = f"R{k:04d}"
        if u["doi"]:
            u["url"] = "https://doi.org/" + u["doi"]
        elif u["openalex"]:
            u["url"] = "https://openalex.org/" + u["openalex"].split("|")[0]
        elif u["arxiv"]:
            u["url"] = "https://arxiv.org/abs/" + u["arxiv"].split("|")[0]
        else:
            u["url"] = "https://www.semanticscholar.org/paper/" + u["s2"].split("|")[0]
    return unique, merges


# ----------------------------------------------------------------------------
# Writers
# ----------------------------------------------------------------------------
def write_sheet(unique: list[dict], path: Path, with_abstract: bool) -> None:
    cols = SHEET_COLUMNS + (["abstract"] if with_abstract else [])
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for u in unique:
            w.writerow(u)


def ris_type(t: str) -> str:
    if re.search(r"conference", t, re.I):
        return "CONF"
    if re.search(r"book-chapter|book", t, re.I):
        return "CHAP"
    if "preprint" in t:
        return "UNPB"
    return "JOUR"


def write_ris(unique: list[dict], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        for u in unique:
            lines = [f"TY  - {ris_type(u['type'])}", f"ID  - {u['rec_id']}", f"TI  - {u['title']}",
                     f"PY  - {u['year']}"]
            if u["venue"]:
                lines.append(f"T2  - {u['venue']}")
            if u["doi"]:
                lines.append(f"DO  - {u['doi']}")
            if u.get("abstract"):
                lines.append(f"AB  - {u['abstract']}")
            lines += [f"UR  - {u['url']}", f"N1  - found_in: {u['found_in']}; record: {u['rec_id']}", "ER  - "]
            f.write("\r\n".join(lines) + "\r\n\r\n")


def seed_check(unique: list[dict]) -> dict:
    dois = {u["doi"] for u in unique} | {d for u in unique for d in u["all_dois"].split("|") if d}
    arx = {a for u in unique for a in u["arxiv"].split("|") if a}
    found = [s for s in SEEDS_DOI if norm_doi(s) in dois]
    return {"doi_seeds_found": len(found), "doi_seeds_total": len(SEEDS_DOI),
            "missing": [s for s in SEEDS_DOI if s not in found],
            "arxiv_seeds_found": [a for a in SEEDS_ARXIV if a in arx]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="output")
    ap.add_argument("--abstracts", action="store_true")
    ap.add_argument("--email")
    ap.add_argument("--openalex-key")
    args = ap.parse_args()
    if requests is None:
        sys.exit("Install requests first: pip install requests")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()

    print("OpenAlex ...", flush=True)
    oa = fetch_openalex(args.email, args.openalex_key, args.abstracts)
    print(f"  {len(oa)} records")
    print("Semantic Scholar ...", flush=True)
    s2_total, s2_all = fetch_semantic_scholar()
    s2_kept = [p for p in s2_all if passes_title_rule(p.get("title") or "")]
    print(f"  {s2_total} returned by API, {len(s2_all)} fetched, {len(s2_kept)} after title rule")
    print("arXiv ...", flush=True)
    ax = fetch_arxiv()
    print(f"  {len(ax)} records")

    recs = to_records(oa, s2_kept, ax)
    unique, merges = deduplicate(recs)
    write_sheet(unique, out / f"04_screening_sheet_{today}.csv", args.abstracts)
    write_ris(unique, out / f"05_records_{today}.ris")
    summary = {
        "date": today,
        "identified": {"OpenAlex": len(oa), "SemanticScholar": len(s2_kept), "arXiv": len(ax),
                       "total": len(recs)},
        "semantic_scholar_before_title_rule": {"api_total": s2_total, "fetched": len(s2_all)},
        "duplicates_removed": len(recs) - len(unique),
        "merges_by_rule": merges,
        "unique_records": len(unique),
        "records_with_check_merge": sum(1 for u in unique if u["check_merge"]),
        "seed_check": seed_check(unique),
        "queries": {"openalex_title": OA_TITLE, "openalex_title_and_abstract": OA_TITLE_ABSTRACT,
                    "openalex_filter": OA_FILTER, "semantic_scholar": S2_QUERY, "arxiv": AX_QUERY},
    }
    (out / f"summary_{today}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("identified", "duplicates_removed", "unique_records",
                                              "seed_check")}, indent=2))


if __name__ == "__main__":
    main()
