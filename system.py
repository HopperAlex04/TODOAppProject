item = {
    "id": int,
    "task_name": str,
    "start_date": str,
    "due_date": str,
    "notes": str,
    "completed": bool,
    "status": str,
}

def create(item: item):
    #command: INSERT INTO todos (task_name, start_date, due_date, notes) VALUES (?, ?, ?, ?)
    pass

def read(id: int):
    #command: SELECT * FROM todos WHERE id = ?
    pass

def update(id: int, item: item):
    # command: Update todos set task_name = ?, start_date = ?, due_date = ?, notes = ? where id = ?
    # Note: Create a helper that calls this using an item created from the user input
    pass

def delete(id: int):
    # command: DELETE FROM todos WHERE id = ?
    pass

def query(start_date: str, end_date: str):
    # command: SELECT * FROM todos WHERE start_date >= ? AND end_date <= ?
    #Note: overload this to accept a single date, and query for all items with that date as the start_date
    pass

def query_all():
    # command: SELECT * FROM todos
    pass

def query_completed():
    # command: SELECT * FROM todos WHERE completed = 1
    pass

def query_not_completed():
    # command: SELECT * FROM todos WHERE completed = 0
    pass