
def test_search_records(client):
    response = client.get("/records/search?q=python&limit=5")

    assert response.status_code == 200
    assert response.json() == {
        "query": "python",
        "limit": 5,
        "records": [],
    }


def test_get_records_without_source_id(client):
    response = client.get("/records/")

    assert response.status_code == 200
    assert response.json() == {
        "source_id": None,
        "records": [],
    }


def test_get_records_with_source_id(client):
    response = client.get("/records/?source_id=3")

    assert response.status_code == 200
    assert response.json() == {
        "source_id": 3,
        "records": [],
    }


def test_get_record(client):
    response = client.get("/records/42")

    assert response.status_code == 200
    assert response.json() == {
        "id": 42,
        "title": "Example record",
        "source_id": 1,
    }
    