# TODO App Learning Plan

This document outlines the knowledge and skills required to build the TODO application, organized by project phase.

---

## Phase 1: Database Schema Design

### Concepts to Learn
- **Relational database fundamentals**: Tables, rows, columns, primary keys
- **SQL data types**: TEXT, INTEGER, DATE representations in SQLite
- **Schema design principles**: Choosing appropriate column types, nullable vs required fields
- **Naming conventions**: snake_case for SQL, consistency across the codebase

### Specific Knowledge Needed
- How SQLite handles dates (stored as TEXT in ISO 8601 format: `YYYY-MM-DD`)
- What a primary key is and why `id` should auto-increment
- Difference between `completed` (boolean) and `status` (enum/text) - decide if you need both

### Resources
- SQLite documentation: https://www.sqlite.org/datatype3.html
- SQL tutorial (W3Schools or SQLBolt)

---

## Phase 2: Database Interface Design

### Concepts to Learn
- **CRUD operations**: The four fundamental database operations (Create, Read, Update, Delete)
- **API/Interface design**: Defining clear inputs and outputs for each operation
- **Error handling strategies**: What to return or raise when something fails
- **Idempotency**: Understanding which operations are safe to retry

### Specific Knowledge Needed
- SQL statements: `INSERT INTO`, `SELECT`, `UPDATE`, `DELETE`
- SQL `WHERE` clauses for filtering
- What "graceful error handling" means in practice:
  - Return `None` or an empty result?
  - Raise a custom exception?
  - Return a success/failure status?

### Design Decisions to Make
- Does `READ` return a dictionary, a tuple, or a custom object?
- Does `INSERT` return the new ID, the full record, or just success/failure?
- How does `UPDATE` handle partial updates (only some fields provided)?

---

## Phase 3: Database Implementation

### Concepts to Learn
- **Python's `sqlite3` module**: Connection, cursor, execute, commit
- **SQL injection and parameterized queries**: Never concatenate user input into SQL strings
- **Context managers**: Using `with` statements for safe database connections
- **Transaction basics**: When changes are saved (commit) vs rolled back

### Specific Knowledge Needed

#### Connecting to SQLite
```python
import sqlite3

# Basic connection
conn = sqlite3.connect("todos.db")
cursor = conn.cursor()

# Using context manager (preferred)
with sqlite3.connect("todos.db") as conn:
    cursor = conn.cursor()
    # work with database
    conn.commit()
```

#### Parameterized Queries (Critical for Security)
```python
# WRONG - SQL injection vulnerability
cursor.execute(f"SELECT * FROM todos WHERE id = {user_input}")

# CORRECT - parameterized query
cursor.execute("SELECT * FROM todos WHERE id = ?", (user_input,))
```

#### Creating a Table
```python
cursor.execute("""
    CREATE TABLE IF NOT EXISTS todos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task_name TEXT NOT NULL,
        start_date TEXT,
        creation_time TEXT,
        due_date TEXT,
        completed INTEGER DEFAULT 0,
        status TEXT,
        notes TEXT
    )
""")
```

### Resources
- Python docs: https://docs.python.org/3/library/sqlite3.html
- SQLite tutorial for Python (Real Python has a good one)

---

## Phase 4: System Layer Implementation (Tests First)

### Concepts to Learn
- **Test-Driven Development (TDD)**: Write tests before implementation
- **Python's `unittest` or `pytest`**: Test frameworks
- **Test fixtures**: Setting up and tearing down test data
- **Assertions**: Verifying expected vs actual results

### Specific Knowledge Needed

#### Basic pytest Structure
```python
# test_database.py
import pytest
from database import create_todo, get_todo, delete_todo

def test_create_todo_returns_id():
    result = create_todo(task_name="Test task")
    assert result is not None
    assert isinstance(result, int)

def test_get_nonexistent_todo_returns_none():
    result = get_todo(id=99999)
    assert result is None

def test_delete_todo_removes_from_database():
    todo_id = create_todo(task_name="To be deleted")
    delete_todo(todo_id)
    assert get_todo(todo_id) is None
```

#### Test Database Isolation
```python
import os
import pytest

@pytest.fixture(autouse=True)
def test_database():
    """Use a fresh test database for each test."""
    os.environ["TESTING"] = "1"
    # Setup: could create tables here
    yield
    # Teardown: delete test database
    if os.path.exists("test_todos.db"):
        os.remove("test_todos.db")
```

### Testing Strategy
1. Test each CRUD operation independently
2. Test error cases (item not found, invalid input)
3. Test constraints (empty task_name should fail, due_date before start_date should fail)

### Resources
- pytest documentation: https://docs.pytest.org/
- "TDD by Example" concepts (can find summaries online)

---

## Phase 5: CLI Implementation

### Concepts to Learn
- **Python's `cmd` module**: Built-in framework for interactive command interpreters
- **Input parsing**: Breaking user input into commands and arguments
- **User experience basics**: Help text, error messages, confirmation prompts

### Specific Knowledge Needed

#### Basic cmd Structure
```python
import cmd

class TodoCLI(cmd.Cmd):
    intro = "Welcome to TODO App. Type 'help' for commands."
    prompt = "todo> "

    def do_add(self, arg):
        """Add a new task: add <task_name>"""
        if not arg:
            print("Error: Task name required")
            return
        # Call your database layer here
        print(f"Added task: {arg}")

    def do_list(self, arg):
        """List all tasks"""
        # Call your database layer here
        pass

    def do_quit(self, arg):
        """Exit the application"""
        print("Goodbye!")
        return True  # Returning True exits the loop

if __name__ == "__main__":
    TodoCLI().cmdloop()
```

#### What cmd Gives You for Free
- Automatic `help` command that lists all commands
- Automatic `help <command>` that shows docstrings
- Command history (up arrow)
- Tab completion (can be customized)

### Resources
- Python docs: https://docs.python.org/3/library/cmd.html
- Real Python cmd tutorial

---

## Summary: Learning Sequence

| Order | Topic | Why It's Needed |
|-------|-------|-----------------|
| 1 | SQL basics (CREATE, INSERT, SELECT, UPDATE, DELETE) | Foundation for all database work |
| 2 | Python sqlite3 module | Connect Python to SQLite |
| 3 | Parameterized queries | Security - avoid SQL injection |
| 4 | pytest basics | Test your code as you build |
| 5 | Python cmd module | Build the CLI interface |
| 6 | Error handling patterns | Make the app robust |

---

## Optional Future Learning

Once V1 is complete, consider exploring:
- **SQLAlchemy**: ORM for more complex database work
- **Type hints**: `def get_todo(id: int) -> dict | None:`
- **Logging**: Replace print statements with proper logging
- **Flask**: Add a REST API layer
- **Docker**: Package the application for deployment
