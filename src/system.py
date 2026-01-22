from dataclasses import dataclass, field
from datetime import date
from typing import Optional
from copy import deepcopy


@dataclass(kw_only=True)
class Item:
    """
    Represents a TODO item.
    
    Attributes:
        id: Unique identifier, assigned automatically on creation.
        task_name: Name/title of the task (required).
        start_date: When the task starts (YYYY-MM-DD format).
        due_date: When the task is due (YYYY-MM-DD format).
        notes: Additional notes about the task.
        completed: Whether the task is done.
        status: Current status ("Pending", "In Progress", "Completed").
    """
    id: int | None = None
    task_name: str
    start_date: str
    due_date: str
    notes: str = ""
    completed: bool = False
    status: str = "Pending"


class ItemNotFoundError(Exception):
    """Raised when an item with the given ID does not exist."""
    pass


class ValidationError(Exception):
    """Raised when item data fails validation."""
    pass


# For testing purposes - will be replaced with SQLite
_fake_db: dict[int, Item] = {}
_next_id: int = 1


def _validate_item(item: Item) -> None:
    """
    Validate item data before creating or updating.
    
    Raises:
        ValidationError: If validation fails.
    """
    if not item.task_name or not item.task_name.strip():
        raise ValidationError("task_name cannot be empty")
    
    if date.fromisoformat(item.due_date) < date.fromisoformat(item.start_date): #Make sure due date is after start date
        raise ValidationError("due_date cannot be before start_date")

def create(item: Item) -> Item:
    """
    Create a new TODO item in the database.
    
    The item's id, completed, and status fields are set automatically.
    
    Args:
        item: The item to create (id will be overwritten).
        
    Returns:
        The created item with its assigned id.
        
    Raises:
        ValidationError: If the item data is invalid.
    """
    # SQL: INSERT INTO todos (task_name, start_date, due_date, notes) VALUES (?, ?, ?, ?)
    global _next_id
    _validate_item(item)
    
    item.id = _next_id
    item.completed = False
    item.status = "Pending"
    _fake_db[item.id] = item
    _next_id += 1
    return item


def read(id: int) -> Item:
    """
    Retrieve a TODO item by its ID.
    
    Args:
        id: The unique identifier of the item.
        
    Returns:
        The item with the given id.
        
    Raises:
        ItemNotFoundError: If no item exists with the given id.
    """
    # SQL: SELECT * FROM todos WHERE id = ?
    item = _fake_db.get(id)
    if item is None:
        raise ItemNotFoundError(f"Item with id {id} not found")
    return item


def update(id: int, item: Item) -> tuple[Item, Item]:
    """
    Update an existing TODO item.
    
    Args:
        id: The id of the item to update.
        item: The new item data to store.
        
    Returns:
        A tuple of (old_item, new_item) for comparison/undo purposes.
        
    Raises:
        ItemNotFoundError: If no item exists with the given id.
        ValidationError: If the new item data is invalid.
    """
    # SQL: UPDATE todos SET task_name=?, start_date=?, due_date=?, notes=?, completed=?, status=? WHERE id=?
    _validate_item(item)
    old_item = deepcopy(read(id))  # Get copy of old state
    
    item.id = id  # Ensure the id stays consistent
    _fake_db[id] = item
    return old_item, item


def delete(id: int) -> Item:
    """
    Delete a TODO item by its ID.
    
    Args:
        id: The unique identifier of the item to delete.
        
    Returns:
        The deleted item (for undo/confirmation purposes).
        
    Raises:
        ItemNotFoundError: If no item exists with the given id.
    """
    # SQL: DELETE FROM todos WHERE id = ?
    item = _fake_db.pop(id, None)
    if item is None:
        raise ItemNotFoundError(f"Item with id {id} not found")
    return item


def query(start_date: str, end_date: str | None = None) -> list[Item]:
    """
    Query items by date range.
    
    Args:
        start_date: The earliest start_date to include (YYYY-MM-DD).
        end_date: The latest start_date to include (YYYY-MM-DD).
                  If None, only items matching start_date exactly are returned.
        
    Returns:
        List of items within the date range, ordered by start_date.
    """
    # SQL: SELECT * FROM todos WHERE start_date >= ? AND start_date <= ?
    if end_date is None:
        end_date = start_date
    
    results = [
        item for item in _fake_db.values()
        if start_date <= item.start_date <= end_date
    ]
    return sorted(results, key=lambda x: x.start_date)


def query_all() -> list[Item]:
    """
    Retrieve all TODO items.
    
    Returns:
        List of all items, ordered by id.
    """
    # SQL: SELECT * FROM todos
    return sorted(_fake_db.values(), key=lambda x: x.id)


def query_completed() -> list[Item]:
    """
    Retrieve all completed TODO items.
    
    Returns:
        List of completed items, ordered by id.
    """
    # SQL: SELECT * FROM todos WHERE completed = 1
    return sorted(
        [item for item in _fake_db.values() if item.completed],
        key=lambda x: x.id
    )


def query_not_completed() -> list[Item]:
    """
    Retrieve all incomplete TODO items.
    
    Returns:
        List of incomplete items, ordered by id.
    """
    # SQL: SELECT * FROM todos WHERE completed = 0
    return sorted(
        [item for item in _fake_db.values() if not item.completed],
        key=lambda x: x.id
    )