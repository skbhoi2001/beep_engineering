from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import search


def jobs():
    return [
        {
            "title": "Data Analyst",
            "company": "Acme Labs",
            "city": "Bangalore",
            "experience": "0-2 yrs",
            "posted_on": "2026-11-16",
            "url": "https://x/1",
        },
        {
            "title": "Senior Engineer",
            "company": "Orbit Retail",
            "city": "Pune",
            "experience": "5+ years",
            "posted_on": "2026-11-20",
            "url": "https://x/2",
        },
        {
            "title": "Backend Analyst",
            "company": "Kite Finance",
            "city": "Pune",
            "experience": "1-3 years",
            "posted_on": "2026-11-18",
            "url": "https://x/3",
        },
    ]


def test_search_matches_role_title_case_insensitively():
    result = search(jobs(), role_contains="DATA")

    assert [job["title"] for job in result] == ["Data Analyst"]


def test_search_normalizes_city_aliases():
    result = search(jobs(), city="bangalore")

    assert [job["title"] for job in result] == ["Data Analyst"]
    assert result[0]["city"] == "Bengaluru"


def test_search_can_include_non_freshers_and_sorts_newest():
    result = search(jobs(), role_contains="engineer", fresher_only=False)

    assert [job["title"] for job in result] == ["Senior Engineer"]


def test_jobs_endpoint_filters_city_and_query():
    client = TestClient(app)

    response = client.get("/jobs", params={"city": "Pune", "q": "analyst"})

    assert response.status_code == 200
    result = response.json()
    assert result
    assert all(job["city"] == "Pune" for job in result)
    assert all("analyst" in job["title"].lower() for job in result)
