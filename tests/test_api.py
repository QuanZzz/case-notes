from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_list_all_cases():
    r = client.get("/cases")
    assert r.status_code == 200
    assert len(r.json()) >= 2


def test_search_is_case_insensitive_on_title_and_notes():
    by_notes = client.get("/cases", params={"q": "CONTRACT"}).json()
    assert [c["title"] for c in by_notes] == ["Smith v. Jones"]

    by_title = client.get("/cases", params={"q": "lease"}).json()
    assert [c["title"] for c in by_title] == ["Lease review"]


def test_search_with_no_match_returns_empty_list():
    assert client.get("/cases", params={"q": "zzz-no-match"}).json() == []


def test_get_case_and_404():
    assert client.get("/cases/1").json()["client"] == "Smith"
    r = client.get("/cases/9999")
    assert r.status_code == 404


def test_create_case_assigns_new_id():
    r = client.post("/cases", json={"title": "Test matter", "client": "Test Co", "notes": "demo"})
    assert r.status_code == 201
    new = r.json()
    assert client.get(f"/cases/{new['id']}").json()["title"] == "Test matter"


def test_create_case_rejects_empty_title():
    r = client.post("/cases", json={"title": "", "client": "Test Co"})
    assert r.status_code == 422
