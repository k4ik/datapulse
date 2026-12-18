
def get_auth_headers(client):
    credentials = {
        "email": "sources_test@example.com",
        "password": "TestPassword123",
    }

    client.post("/auth/register", json=credentials)

    response = client.post("/auth/login", json=credentials)
    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_create_source(client):
    headers = get_auth_headers(client)

    payload = {
        "name": "GitHub API",
        "url": "https://api.github.com",
        "description": "Public GitHub API",
        "is_active": True,
        "category": "Development",
        "metadata": {
            "author": "GitHub",
            "website": "https://github.com",
            "tags": ["api", "development"],
        },
        "priority": 3,
    }

    response = client.post("/sources/", json=payload, headers=headers)

    assert response.status_code == 201

    data = response.json()
    assert data["name"] == "GitHub API"
    assert data["category"] == "Development"
    assert data["priority"] == 3
    assert data["metadata"]["author"] == "GitHub"
    assert "id" in data


def test_get_sources(client):
    headers = get_auth_headers(client)

    response = client.get("/sources/", headers=headers)

    assert response.status_code == 200
    assert response.json() == []


def test_get_source_not_found(client):
    headers = get_auth_headers(client)

    response = client.get("/sources/999", headers=headers)

    assert response.status_code == 404


def test_update_source(client):
    headers = get_auth_headers(client)

    payload = {
        "name": "GitHub API",
        "url": "https://api.github.com",
        "description": "Public GitHub API",
        "is_active": True,
        "category": "Development",
        "metadata": {
            "author": "GitHub",
            "website": "https://github.com",
            "tags": ["api"],
        },
        "priority": 3,
    }

    created = client.post("/sources/", json=payload, headers=headers)
    assert created.status_code == 201

    source_id = created.json()["id"]

    response = client.patch(
        f"/sources/{source_id}",
        json={"name": "GitHub API v2"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "GitHub API v2"


def test_delete_source(client):
    headers = get_auth_headers(client)

    payload = {
        "name": "GitHub API",
        "url": "https://api.github.com",
        "description": "Public GitHub API",
        "is_active": True,
        "category": "Development",
        "metadata": {
            "author": "GitHub",
            "website": "https://github.com",
            "tags": ["api"],
        },
        "priority": 3,
    }

    created = client.post("/sources/", json=payload, headers=headers)
    assert created.status_code == 201

    source_id = created.json()["id"]

    response = client.delete(
        f"/sources/{source_id}",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.get(
        f"/sources/{source_id}",
        headers=headers,
    )

    assert response.status_code == 404


def test_user_cannot_access_another_users_source(client):
    alice = {
        "email": "alice@example.com",
        "password": "Password123",
    }
    bob = {
        "email": "bob@example.com",
        "password": "Password123",
    }

    client.post("/auth/register", json=alice)
    client.post("/auth/register", json=bob)

    alice_token = client.post("/auth/login", json=alice).json()["access_token"]
    bob_token = client.post("/auth/login", json=bob).json()["access_token"]

    alice_headers = {"Authorization": f"Bearer {alice_token}"}
    bob_headers = {"Authorization": f"Bearer {bob_token}"}

    payload = {
        "name": "Bob's API",
        "url": "https://api.github.com",
        "description": "Bob's source",
        "is_active": True,
        "category": "Development",
        "metadata": {"author": "Bob", "website": "https://github.com", "tags": []},
        "priority": 3,
    }

    created = client.post("/sources/", json=payload, headers=bob_headers)
    assert created.status_code == 201

    source_id = created.json()["id"]

    # Alice cannot retrieve Bob's source.
    response = client.get(f"/sources/{source_id}", headers=alice_headers)
    assert response.status_code == 404

    # Alice cannot update Bob's source.
    response = client.patch(
        f"/sources/{source_id}",
        json={"name": "Hacked"},
        headers=alice_headers,
    )
    assert response.status_code == 404

    # Alice cannot delete Bob's source.
    response = client.delete(
        f"/sources/{source_id}",
        headers=alice_headers,
    )
    assert response.status_code == 404

    # Bob still owns the original source.
    response = client.get(f"/sources/{source_id}", headers=bob_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Bob's API"
