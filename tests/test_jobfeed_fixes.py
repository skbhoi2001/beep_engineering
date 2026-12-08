from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import dedupe, min_years, normalize_city, search


def test_search_happy_path():
    jobs = [{"title": "Data Analyst", "company": "Acme Labs", "city": "Pune", "experience": "0-2 yrs", "posted_on": "2026-11-16", "url": "https://x/1"}]

    assert [job["title"] for job in search(jobs, city="Pune", role_contains="analyst")] == ["Data Analyst"]


def test_search_empty_results():
    jobs = [{"title": "Data Analyst", "company": "Acme Labs", "city": "Pune", "experience": "0-2 yrs", "posted_on": "2026-11-16", "url": "https://x/1"}]

    assert search(jobs, role_contains="designer") == []


def test_search_role_match_is_case_insensitive():
    jobs = [{"title": "Data Analyst", "company": "Acme Labs", "city": "Pune", "experience": "0-2 yrs", "posted_on": "2026-11-16", "url": "https://x/1"}]

    assert len(search(jobs, role_contains="DATA")) == 1


def test_search_city_aliases_are_normalized():
    jobs = [{"title": "Data Analyst", "company": "Acme Labs", "city": "Bangalore", "experience": "0-2 yrs", "posted_on": "2026-11-16", "url": "https://x/1"}]

    result = search(jobs, city="bangalore")

    assert len(result) == 1
    assert result[0]["city"] == "Bengaluru"


def test_search_includes_exactly_one_year():
    jobs = [{"title": "Backend Engineer", "company": "Kite Finance", "city": "Pune", "experience": "1 year", "posted_on": "2026-11-16", "url": "https://x/1"}]

    assert len(search(jobs)) == 1


def test_city_alias_case_bug_regression():
    assert normalize_city("Bangalore") == "Bengaluru"
    assert normalize_city("PUNE") == "Pune"


def test_min_years_range_bug_regression():
    assert min_years("0-2 yrs") == 0
    assert min_years("1-3 years") == 1


def test_dedupe_case_and_tracking_bug_regression():
    a = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune", "url": "https://x/1"}
    b = {"company": "Acme Labs", "title": "DATA ANALYST", "city": "pune", "url": "https://x/1?utm_source=feed"}

    assert len(dedupe([a, b])) == 1


def test_jobs_endpoint_happy_path():
    client = TestClient(app)

    response = client.get("/jobs", params={"city": "Pune", "q": "analyst"})

    assert response.status_code == 200
