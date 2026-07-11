import pytest

from backend.app.services.traffic_simulator import generate_traffic_sample


@pytest.mark.asyncio
async def test_root_endpoint(client):
    """Test the root endpoint returns app metadata."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "running"
    assert "name" in data
    assert "version" in data


@pytest.mark.asyncio
async def test_health_endpoint(client):
    """Test the health check endpoint returns success."""
    response = await client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "model_loaded" in data
    assert "websocket_clients" in data


@pytest.mark.asyncio
async def test_auth_flow(client):
    """Test register, login and get profile flows."""
    # 1. Login with default admin
    login_response = await client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin123"}
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data
    token = login_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Get profile
    profile_response = await client.get("/api/auth/me", headers=headers)
    assert profile_response.status_code == 200
    profile_data = profile_response.json()
    assert profile_data["username"] == "admin"
    assert profile_data["role"] == "admin"

    # 3. Create a new user (admin required)
    new_user_payload = {
        "username": "analyst_bob",
        "email": "bob@nids.local",
        "password": "bobpassword123",
        "role": "analyst"
    }
    register_response = await client.post(
        "/api/auth/register",
        json=new_user_payload,
        headers=headers
    )
    assert register_response.status_code == 200
    register_data = register_response.json()
    assert register_data["username"] == "analyst_bob"
    assert register_data["role"] == "analyst"

    # 4. Login as new user
    user_login_response = await client.post(
        "/api/auth/login",
        json={"username": "analyst_bob", "password": "bobpassword123"}
    )
    assert user_login_response.status_code == 200
    user_token = user_login_response.json()["access_token"]
    user_headers = {"Authorization": f"Bearer {user_token}"}

    # 5. Non-admin should fail to register another user
    fail_register_response = await client.post(
        "/api/auth/register",
        json={
            "username": "viewer_alice",
            "email": "alice@nids.local",
            "password": "alicepassword123",
            "role": "viewer"
        },
        headers=user_headers
    )
    assert fail_register_response.status_code == 403


@pytest.mark.asyncio
async def test_prediction_endpoint(client):
    """Test prediction endpoint with mock feature payload."""
    # Authenticate
    login_response = await client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin123"}
    )
    headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

    sample = generate_traffic_sample()
    payload = {
        "features": sample["features"],
        "source_ip": sample["source_ip"],
        "dest_ip": sample["dest_ip"],
        "protocol": sample["protocol"]
    }

    # Post prediction
    response = await client.post("/api/predict", json=payload, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "prediction" in data
    assert "attack_type" in data
    assert "confidence" in data
    assert "insight" in data
    assert "severity" in data


@pytest.mark.asyncio
async def test_alerts_and_logs(client):
    """Test alert retrieval, statistics and logs."""
    # Authenticate
    login_response = await client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin123"}
    )
    headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

    # Get Alerts
    alerts_response = await client.get("/api/alerts", headers=headers)
    assert alerts_response.status_code == 200
    alerts_data = alerts_response.json()
    assert "alerts" in alerts_data
    assert "total" in alerts_data

    # Get History
    history_response = await client.get("/api/history", headers=headers)
    assert history_response.status_code == 200
    history_data = history_response.json()
    assert "logs" in history_data
    assert "total" in history_data

    # Get Statistics
    stats_response = await client.get("/api/statistics", headers=headers)
    assert stats_response.status_code == 200
    stats_data = stats_response.json()
    assert "dashboard" in stats_data
    assert "attack_distribution" in stats_data
    assert "protocol_distribution" in stats_data
