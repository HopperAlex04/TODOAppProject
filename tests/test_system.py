import pytest

from src.system import (
    create, read, update, delete,
    query, query_all, query_completed, query_not_completed,
    _fake_db, Item, ItemNotFoundError, ValidationError
)


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def sample_item() -> Item:
    """Provides a basic valid item for testing."""
    return Item(
        task_name="Test Task",
        start_date="2026-01-01",
        due_date="2026-01-01"
    )


@pytest.fixture
def created_item(sample_item: Item) -> Item:
    """Provides an item that has already been created in the database."""
    return create(sample_item)


# =============================================================================
# Create Tests
# =============================================================================

def test_create_item(sample_item: Item):
    """Test that create() assigns an ID and sets defaults."""
    result = create(sample_item)
    
    assert result.id is not None
    assert result.id == 1  # First item gets ID 1
    assert result.id in _fake_db
    assert _fake_db[result.id] == result
    assert result.completed == False
    assert result.status == "Pending"
    assert result.notes == ""


def test_create_multiple_items_get_unique_ids():
    """Test that each created item gets a unique, incrementing ID."""
    item1 = create(Item(task_name="Task 1", start_date="2026-01-01", due_date="2026-01-01"))
    item2 = create(Item(task_name="Task 2", start_date="2026-01-01", due_date="2026-01-01"))
    item3 = create(Item(task_name="Task 3", start_date="2026-01-01", due_date="2026-01-01"))
    
    assert item1.id == 1
    assert item2.id == 2
    assert item3.id == 3


def test_create_item_with_empty_name_raises_error():
    """Test that creating an item with empty task_name raises ValidationError."""
    with pytest.raises(ValidationError, match="task_name cannot be empty"):
        create(Item(task_name="", start_date="2026-01-01", due_date="2026-01-01"))


def test_create_item_with_whitespace_name_raises_error():
    """Test that creating an item with whitespace-only task_name raises ValidationError."""
    with pytest.raises(ValidationError, match="task_name cannot be empty"):
        create(Item(task_name="   ", start_date="2026-01-01", due_date="2026-01-01"))


def test_create_item_due_before_start_raises_error():
    """Test that due_date before start_date raises ValidationError."""
    with pytest.raises(ValidationError, match="due_date cannot be before start_date"):
        create(Item(task_name="Task", start_date="2026-01-15", due_date="2026-01-01"))


# =============================================================================
# Read Tests
# =============================================================================

def test_read_item(created_item: Item):
    """Test that read() returns the correct item."""
    result = read(created_item.id)
    
    assert result == created_item
    assert result.id == created_item.id
    assert result.task_name == "Test Task"


def test_read_nonexistent_item_raises_error():
    """Test that reading a non-existent ID raises ItemNotFoundError."""
    with pytest.raises(ItemNotFoundError, match="Item with id 999 not found"):
        read(999)


# =============================================================================
# Update Tests
# =============================================================================

def test_update_item(created_item: Item):
    """Test that update() modifies the item and returns old/new state."""
    updated = Item(
        task_name="Updated Task",
        start_date="2026-01-01",
        due_date="2026-01-02",
        notes="Updated notes"
    )
    old_item, new_item = update(created_item.id, updated)
    
    # Old item should have original values
    assert old_item.task_name == "Test Task"
    assert old_item.notes == ""
    
    # New item should have updated values
    assert new_item.task_name == "Updated Task"
    assert new_item.notes == "Updated notes"
    assert new_item.id == created_item.id  # ID preserved
    
    # Database should have new item
    assert _fake_db[created_item.id].task_name == "Updated Task"


def test_update_preserves_id(created_item: Item):
    """Test that update() keeps the same ID even if item has different ID set."""
    updated = Item(
        id=999,  # Try to set a different ID
        task_name="Updated Task",
        start_date="2026-01-01",
        due_date="2026-01-01"
    )
    _, new_item = update(created_item.id, updated)
    
    assert new_item.id == created_item.id  # Original ID, not 999


def test_update_nonexistent_item_raises_error():
    """Test that updating a non-existent ID raises ItemNotFoundError."""
    with pytest.raises(ItemNotFoundError):
        update(999, Item(task_name="Task", start_date="2026-01-01", due_date="2026-01-01"))


def test_update_with_invalid_data_raises_error(created_item: Item):
    """Test that update() validates the new data."""
    with pytest.raises(ValidationError, match="task_name cannot be empty"):
        update(created_item.id, Item(task_name="", start_date="2026-01-01", due_date="2026-01-01"))


# =============================================================================
# Delete Tests
# =============================================================================

def test_delete_item(created_item: Item):
    """Test that delete() removes the item and returns it."""
    item_id = created_item.id
    result = delete(item_id)
    
    assert result.id == item_id
    assert item_id not in _fake_db


def test_delete_nonexistent_item_raises_error():
    """Test that deleting a non-existent ID raises ItemNotFoundError."""
    with pytest.raises(ItemNotFoundError, match="Item with id 999 not found"):
        delete(999)

# =============================================================================
# Query Tests
# =============================================================================

def test_query_by_date_range():
    """Test that query() returns items within the date range."""
    item1 = create(Item(task_name="Task 1", start_date="2026-01-01", due_date="2026-01-01"))
    item2 = create(Item(task_name="Task 2", start_date="2026-01-15", due_date="2026-01-15"))
    item3 = create(Item(task_name="Task 3", start_date="2026-01-31", due_date="2026-01-31"))
    
    result = query(start_date="2026-01-01", end_date="2026-01-20")
    
    assert len(result) == 2
    assert item1 in result
    assert item2 in result
    assert item3 not in result


def test_query_single_date():
    """Test that query() with no end_date matches exact start_date."""
    item1 = create(Item(task_name="Task 1", start_date="2026-01-15", due_date="2026-01-15"))
    item2 = create(Item(task_name="Task 2", start_date="2026-01-16", due_date="2026-01-16"))
    
    result = query(start_date="2026-01-15")
    
    assert len(result) == 1
    assert result[0] == item1


def test_query_returns_sorted_by_date():
    """Test that query results are sorted by start_date."""
    item3 = create(Item(task_name="Task 3", start_date="2026-01-20", due_date="2026-01-20"))
    item1 = create(Item(task_name="Task 1", start_date="2026-01-05", due_date="2026-01-05"))
    item2 = create(Item(task_name="Task 2", start_date="2026-01-10", due_date="2026-01-10"))
    
    result = query(start_date="2026-01-01", end_date="2026-01-31")
    
    assert result == [item1, item2, item3]  # Sorted by date, not creation order


def test_query_empty_range():
    """Test that query() returns empty list when no items match."""
    create(Item(task_name="Task", start_date="2026-01-15", due_date="2026-01-15"))
    
    result = query(start_date="2026-02-01", end_date="2026-02-28")
    
    assert result == []


def test_query_all_items():
    """Test that query_all() returns all items sorted by id."""
    item1 = create(Item(task_name="Task 1", start_date="2026-01-01", due_date="2026-01-01"))
    item2 = create(Item(task_name="Task 2", start_date="2026-01-02", due_date="2026-01-02"))
    item3 = create(Item(task_name="Task 3", start_date="2026-01-03", due_date="2026-01-03"))
    
    result = query_all()
    
    assert result == [item1, item2, item3]


def test_query_all_empty_db():
    """Test that query_all() returns empty list when database is empty."""
    result = query_all()
    assert result == []


def test_query_completed_items():
    """Test that query_completed() returns only completed items."""
    item1 = create(Item(task_name="Task 1", start_date="2026-01-01", due_date="2026-01-01"))
    item2 = create(Item(task_name="Task 2", start_date="2026-01-02", due_date="2026-01-02"))
    item3 = create(Item(task_name="Task 3", start_date="2026-01-03", due_date="2026-01-03"))
    
    # Mark item1 and item3 as completed
    update(item1.id, Item(task_name="Task 1", start_date="2026-01-01", due_date="2026-01-01", completed=True))
    update(item3.id, Item(task_name="Task 3", start_date="2026-01-03", due_date="2026-01-03", completed=True))
    
    result = query_completed()
    
    assert len(result) == 2
    assert all(item.completed for item in result)
    # Both completed items should be in db
    assert item1.id in _fake_db
    assert item2.id in _fake_db
    assert item3.id in _fake_db


def test_query_not_completed_items():
    """Test that query_not_completed() returns only incomplete items."""
    item1 = create(Item(task_name="Task 1", start_date="2026-01-01", due_date="2026-01-01"))
    item2 = create(Item(task_name="Task 2", start_date="2026-01-02", due_date="2026-01-02"))
    
    # Mark item1 as completed
    update(item1.id, Item(task_name="Task 1", start_date="2026-01-01", due_date="2026-01-01", completed=True))
    
    result = query_not_completed()
    
    assert len(result) == 1
    assert result[0].id == item2.id
    assert result[0].completed == False


def test_query_completed_empty():
    """Test that query_completed() returns empty list when no items are completed."""
    create(Item(task_name="Task 1", start_date="2026-01-01", due_date="2026-01-01"))
    create(Item(task_name="Task 2", start_date="2026-01-02", due_date="2026-01-02"))
    
    result = query_completed()
    
    assert result == []