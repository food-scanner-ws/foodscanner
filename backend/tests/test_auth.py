def test_register(client):
    response = client.post("/api/auth/register", json={"email": "new@example.com", "password": "password123"})
    assert response.status_code == 200
    assert response.json()["email"] == "new@example.com"
    assert "id" in response.json()

def test_login(client, test_user):
    response = client.post("/api/auth/login", data={"username": "test@example.com", "password": "password123"})
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_invalid(client):
    response = client.post("/api/auth/login", data={"username": "wrong@example.com", "password": "password123"})
    assert response.status_code == 401

def test_get_me(client, test_user):
    headers = {"Authorization": f"Bearer {test_user['token']}"}
    response = client.get("/api/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"
