from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_grounded_answer_cites():
    response = client.post("/run", data={"question": "How does the MCP server expose tools?"})
    assert response.status_code == 200
    assert "mcp#" in response.text
    assert "grounded" in response.text

def test_off_topic_refuses():
    response = client.post("/run", data={"question": "What is the capital of France?"})
    assert "insufficient evidence" in response.text
