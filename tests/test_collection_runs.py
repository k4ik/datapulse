
from datetime import datetime, timezone, timedelta

from app.models.collection_run import CollectionRun
from app.services.auth import register_user, authenticate_user


def create_auth_headers(db_session):
    register_user(
        db=db_session,
        email="history@example.com",
        password="StrongPassword123",
    )

    token = authenticate_user(
        db=db_session,
        email="history@example.com",
        password="StrongPassword123",
    )

    return {"Authorization": f"Bearer {token}"}


def create_collection_runs(db_session, count=5):
    now = datetime.now(timezone.utc)

    runs = [
        CollectionRun(
            status="COMPLETED",
            scraped=100 * (i + 1),
            saved=80 * (i + 1),
            skipped=20 * (i + 1),
            started_at=now + timedelta(minutes=i),
            finished_at=now + timedelta(minutes=i, seconds=30),
        )
        for i in range(count)
    ]

    db_session.add_all(runs)
    db_session.commit()


def test_collection_runs_requires_authentication(client):
    response = client.get("/scraping/runs")

    assert response.status_code == 401


def test_get_collection_runs(client, db_session):
    headers = create_auth_headers(db_session)
    create_collection_runs(db_session)

    response = client.get(
        "/scraping/runs",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 5
    assert data[0]["status"] == "COMPLETED"
    assert data[0]["scraped"] == 500
    assert data[0]["saved"] == 400
    assert data[0]["skipped"] == 100


def test_collection_runs_pagination(client, db_session):
    headers = create_auth_headers(db_session)
    create_collection_runs(db_session)

    response = client.get(
        "/scraping/runs?limit=2&offset=1",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]["scraped"] == 400
    assert data[1]["scraped"] == 300


def test_collection_runs_limit_validation(client, db_session):
    headers = create_auth_headers(db_session)

    response = client.get(
        "/scraping/runs?limit=101",
        headers=headers,
    )

    assert response.status_code == 422
