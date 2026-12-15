import pytest
from fastapi.testclient import TestClient

from app.main import app


async def _register_and_login(client, email: str) -> str:
    await client.post("/auth/register", json={"email": email, "password": "password123"})
    resp = await client.post("/auth/login", json={"email": email, "password": "password123"})
    return resp.json()["access_token"]


async def test_register_login_me(client):
    resp = await client.post("/auth/register", json={"email": "a@test.ru", "password": "password123"})
    assert resp.status_code == 201
    assert resp.json()["email"] == "a@test.ru"

    resp = await client.post("/auth/login", json={"email": "a@test.ru", "password": "password123"})
    assert resp.status_code == 200
    token = resp.json()["access_token"]

    resp = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "a@test.ru"


async def test_session_message_and_history(client):
    token = await _register_and_login(client, "b@test.ru")
    headers = {"Authorization": f"Bearer {token}"}

    resp = await client.post("/chat/session", headers=headers)
    assert resp.status_code == 201
    session_id = resp.json()["id"]

    resp = await client.post(f"/chat/message?session_id={session_id}", json={"text": "Где мой заказ?"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["sender"] == "bot"
    assert resp.json()["text"]

    resp = await client.get(f"/chat/history/{session_id}", headers=headers)
    assert resp.status_code == 200
    messages = resp.json()["messages"]
    assert len(messages) == 2
    assert messages[0]["sender"] == "user"
    assert messages[1]["sender"] == "bot"


async def test_history_denied_for_other_user(client):
    token_a = await _register_and_login(client, "a@test.ru")
    token_b = await _register_and_login(client, "b@test.ru")
    resp = await client.post("/chat/session", headers={"Authorization": f"Bearer {token_a}"})
    session_id = resp.json()["id"]

    resp = await client.get(f"/chat/history/{session_id}", headers={"Authorization": f"Bearer {token_b}"})
    assert resp.status_code == 403

    resp = await client.get("/chat/history/9999", headers={"Authorization": f"Bearer {token_a}"})
    assert resp.status_code == 404


async def test_empty_message_422(client):
    token = await _register_and_login(client, "c@test.ru")
    headers = {"Authorization": f"Bearer {token}"}
    resp = await client.post("/chat/session", headers=headers)
    session_id = resp.json()["id"]

    resp = await client.post(f"/chat/message?session_id={session_id}", json={"text": "   "}, headers=headers)
    assert resp.status_code == 422


def test_ws_chat():
    import anyio
    from httpx import ASGITransport, AsyncClient

    async def prepare() -> str:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            return await _register_and_login(ac, "ws@test.ru")

    token = anyio.run(prepare)
    with TestClient(app).websocket_connect(f"/ws/chat?token={token}") as ws:
        data = ws.receive_json()
        assert data["type"] == "session"
        ws.send_json({"text": "привет"})
        resp = ws.receive_json()
        assert resp["type"] == "reply"
        assert "бот поддержки" in resp["text"].lower()
