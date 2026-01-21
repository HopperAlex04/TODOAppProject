import pytest
from src.system import _fake_db
import src.system as system

@pytest.fixture(autouse=True)
def reset_db():
    """Clear database before each test."""
    _fake_db.clear()
    system._next_id = 1
    yield  # Test runs here