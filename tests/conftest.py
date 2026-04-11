import pytest
from fastapi.testclient import TestClient
from src.app import app, activities


@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    return TestClient(app)


@pytest.fixture
def reset_activities():
    """Reset activities to a known state before each test"""
    original_state = {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Test Activity": {
            "description": "Test activity for testing",
            "schedule": "Monday, 5:00 PM - 6:00 PM",
            "max_participants": 2,
            "participants": []
        }
    }
    activities.clear()
    activities.update(original_state)
    yield
    activities.clear()
    activities.update(original_state)
