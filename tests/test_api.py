import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_create_task_with_mocked_external_api(mocker):
    mock_summary = "Mocked Summary"
    mocker.patch("app.main.generate_ai_summary", return_value=mock_summary)
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        payload = {"title": "Test Task", "description": "This is a test description"}
        response = await ac.post("/tasks/", json=payload)
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["ai_summary"] == mock_summary

@pytest.mark.asyncio
async def test_read_tasks():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/tasks/")
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)