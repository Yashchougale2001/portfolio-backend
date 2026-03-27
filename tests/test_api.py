"""Core API endpoint tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_list_projects_empty(client: AsyncClient):
    response = await client.get("/api/v1/projects")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["projects"] == []


@pytest.mark.asyncio
async def test_list_blogs_empty(client: AsyncClient):
    response = await client.get("/api/v1/blogs")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_project_not_found(client: AsyncClient):
    response = await client.get("/api/v1/projects/nonexistent-slug")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_contact_message(client: AsyncClient):
    response = await client.post("/api/v1/contact", json={
        "name": "Test User",
        "email": "test@example.com",
        "subject": "Hello",
        "message": "Test message",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test User"
    assert data["is_read"] is False


@pytest.mark.asyncio
async def test_terminal_help(client: AsyncClient):
    response = await client.post("/api/v1/terminal/command", json={"command": "help"})
    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "success"
    assert "help" in data["output"].lower()


@pytest.mark.asyncio
async def test_terminal_unknown_command(client: AsyncClient):
    response = await client.post("/api/v1/terminal/command", json={"command": "foobar"})
    assert response.status_code == 200
    assert response.json()["type"] == "error"


@pytest.mark.asyncio
async def test_analytics_track(client: AsyncClient):
    response = await client.post("/api/v1/analytics/track", json={
        "event_type": "page_view",
        "page": "/test",
    })
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_auth_login_invalid(client: AsyncClient):
    response = await client.post("/api/v1/auth/login", json={
        "email": "wrong@email.com",
        "password": "wrongpass",
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_admin_requires_auth(client: AsyncClient):
    response = await client.get("/api/v1/admin/analytics")
    assert response.status_code == 403 or response.status_code == 401