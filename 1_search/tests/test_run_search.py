import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_search as rs  # noqa: E402

OA = json.loads(Path(__file__).with_name("fixture_openalex.json").read_text())
S2 = json.loads(Path(__file__).with_name("fixture_s2.json").read_text())
ATOM = Path(__file__).with_name("fixture_arxiv.xml").read_text()


def test_normalisers():
    assert rs.norm_doi("https://doi.org/10.1109/TSG.2017.2753802") == "10.1109/tsg.2017.2753802"
    assert rs.norm_doi("http://dx.doi.org/10.1/ABC") == "10.1/abc"
    assert rs.norm_arxiv("arXiv:2501.05000v3") == "2501.05000"
    assert rs.norm_title("Beyond Weather Correlation: A Study") == rs.norm_title("Beyond weather correlation a study")
    assert rs.norm_title("Ząbkowski") == "zabkowski"


def test_title_rule():
    assert rs.passes_title_rule("Short-Term Residential Load Forecasting Based on LSTM")
    assert rs.passes_title_rule("Forecasting Electricity Smart Meter Data")
    assert rs.passes_title_rule("Predicting the Household Power Consumption Using CNN-LSTM")
    assert not rs.passes_title_rule("Model predictive control for residential heat pumps")  # NOT rule
    assert not rs.passes_title_rule("Short-term load forecasting at the low voltage level")  # no A term
    assert not rs.passes_title_rule("Residential electricity consumption in China")  # no C term
    assert rs.passes_title_rule(S2[0]["title"])  # 'Household ... Predictive Modeling'


def test_arxiv_parse():
    rows = rs.parse_arxiv(ATOM)
    assert [r["id"] for r in rows] == ["2410.09487", "2501.05000"]
    assert rows[0]["doi"] == "10.1109/access.2025.3648056"
    assert rows[1]["doi"] == "" and rows[1]["year"] == 2025


def test_dedup_rules():
    ax = rs.parse_arxiv(ATOM)
    s2 = S2 + [{"paperId": "x1", "externalIds": {"DOI": "10.1109/ACCESS.2025.3648056", "ArXiv": "2410.09487"},
                "title": "Benchmarking Time Series Foundation Models for Short-Term Household Electricity Load Forecasting",
                "year": 2025, "publicationTypes": ["JournalArticle"], "venue": "IEEE Access"},
               {"paperId": "x2", "externalIds": {"DOI": "10.1016/j.nxener.2026.100851"},
                "title": "Load forecasting for households and energy communities: are deep learning models worth the effort?",
                "year": 2026, "publicationTypes": ["JournalArticle"], "venue": "Next Energy"}]
    oa = OA + [{"id": "https://openalex.org/W1", "doi": "https://doi.org/10.1109/ACCESS.2025.3648056",
                "title": "Benchmarking Time Series Foundation Models for Short-Term Household Electricity Load Forecasting",
                "publication_year": 2025, "type": "article", "primary_location": {"source": {"display_name": "IEEE Access"}}}]
    recs = rs.to_records(oa, s2, ax)
    assert len(recs) == 2 + 1 + 4 + 2
    unique, merges = rs.deduplicate(recs)
    by_title = {u["title"][:20]: u for u in unique}
    meyer = by_title["Benchmarking Time Se"]
    assert meyer["found_in"] == "OpenAlex+SemanticScholar+arXiv"   # DOI + arXiv-id merge
    assert meyer["openalex"] == "W1"
    moos = [u for u in unique if u["title"].lower().startswith("load forecasting for households")]
    assert len(moos) == 1                                          # title merge, years 2025 vs 2026
    assert moos[0]["check_merge"] == ""                            # only one DOI in this cluster
    assert moos[0]["found_in"] == "SemanticScholar+arXiv"
    assert len(unique) == len(recs) - 3
    assert merges["title"] >= 1
    ids = [u["rec_id"] for u in unique]
    assert ids == sorted(ids) and ids[0] == "R0001"


def test_title_merge_needs_close_years():
    a = {"src": "OpenAlex", "id": "W1", "doi": "", "arxiv": "", "year": 2015, "type": "article",
         "title": "Household electricity demand forecasting: a benchmark", "venue": "", "abstract": ""}
    b = dict(a, id="W2", year=2019)
    unique, _ = rs.deduplicate([a, b])
    assert len(unique) == 2


def test_writers(tmp_path):
    unique, _ = rs.deduplicate(rs.to_records(OA, S2, rs.parse_arxiv(ATOM)))
    rs.write_sheet(unique, tmp_path / "s.csv", with_abstract=False)
    rs.write_ris(unique, tmp_path / "r.ris")
    head = (tmp_path / "s.csv").read_text(encoding="utf-8-sig").splitlines()[0]
    assert head == ",".join(rs.SHEET_COLUMNS)
    ris = (tmp_path / "r.ris").read_text(encoding="utf-8")
    assert ris.count("ER  - ") == len(unique)
    assert "TY  - CONF" in ris and "TY  - UNPB" in ris


def test_seed_check():
    u = [{"doi": "10.1109/tsg.2017.2753802", "all_dois": "10.1109/tsg.2017.2753802", "arxiv": "2501.05000"}]
    sc = rs.seed_check(u)
    assert sc["doi_seeds_found"] == 1 and "10.1109/TSG.2017.2753802" not in sc["missing"]
    assert sc["arxiv_seeds_found"] == ["2501.05000"]


def test_queries_match_protocol():
    assert rs.OA_TITLE.endswith('NOT "predictive control"')
    assert "submittedDate:[201401010000 TO 202612312359]" in rs.AX_QUERY
    assert rs.AX_QUERY.count(" OR ") == (13 - 1) + (9 - 1) + (9 - 1)
