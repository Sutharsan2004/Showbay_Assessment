import pytest
from httpx import AsyncClient
from app.main import app

# We create the client INSIDE the test. 
# This guarantees we get a real client object, not a generator.

@pytest.mark.asyncio
async def test_create_task_with_mocked_external_api(mocker):
    # Patch the function in app.main (where it is imported)
    mock_summary = "Mocked Summary"
    mocker.patch("app.main.generate_ai_summary", return_value=mock_summary)
    
    # Manually create the client here
    async with AsyncClient(app=app, base_url="http://test") as ac:
        payload = {"title": "Test Task", "description": "This is a test description"}
        response = await ac.post("/tasks/", json=payload)
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["ai_summary"] == mock_summary

@pytest.mark.asyncio
async def test_read_tasks():
    # Manually create the client here
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/tasks/")
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)