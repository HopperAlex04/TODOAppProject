from datetime import date
import src.system as system

HELP_TEXT = """
Available commands:
  add task_name start_date due_date [notes]
    - Create a new TODO item
    - Dates must be in YYYY-MM-DD format
    - Example: add Buy groceries 2024-01-15 2024-01-20

  delete id
    - Delete a TODO item by ID
    - Example: delete 1

  read id
    - Display a TODO item by ID
    - Example: read 1

  update id task_name start_date due_date [notes]
    - Update an existing TODO item
    - Dates must be in YYYY-MM-DD format
    - Example: update 1 Complete project 2024-01-15 2024-01-20

  query start_date end_date
    - Query items by date range
    - Dates must be in YYYY-MM-DD format
    - Example: query 2024-01-01 2024-01-31

  query_all
    - Display all TODO items

  query_completed
    - Display all completed TODO items

  query_not_completed
    - Display all incomplete TODO items

  exit
    - Exit the application

  help
    - Show this help message
"""

def validate_date(date_str: str) -> bool:
    try:
        date.fromisoformat(date_str)
        return True
    except ValueError:
        return False


def validate_add(args: list[str]) -> bool:
    valid = True
    
    if len(args) < 3:
        return False
    elif len(args[0].strip()) == 0 or len(args[0].strip()) > 255: #Make sure name fits in db
        valid = False
    elif not validate_date(args[1]) or not validate_date(args[2]): #Make sure dates are valid
        valid = False
    elif date.fromisoformat(args[1]) > date.fromisoformat(args[2]): #Make sure start date is before due date
        valid = False
    return valid

def validate_delete(args: list[str]) -> bool:
    if len(args) != 1:
        return False
    elif not args[0].strip().isdigit():
        return False
    return True

def validate_read(args: list[str]) -> bool:
    if len(args) != 1:
        return False
    elif not args[0].strip().isdigit():
        return False
    return True

def validate_update(args: list[str]) -> bool:
    if len(args) < 4:
        return False
    elif not args[0].strip().isdigit():
        return False
    elif not validate_date(args[1]) or not validate_date(args[2]):
        return False
    elif date.fromisoformat(args[1]) > date.fromisoformat(args[2]):
        return False
    return True

def validate_query(args: list[str]) -> bool:
    if len(args) != 2:
        return False
    elif not validate_date(args[0]) or not validate_date(args[1]):
        return False
    elif date.fromisoformat(args[0]) > date.fromisoformat(args[1]):
        return False
    return True

def generate_item(args: list[str]) -> system.Item:
    return system.Item(
        task_name=args[0].strip(),
        start_date=args[1],
        due_date=args[2],
        notes=args[3].strip() if len(args) > 3 else ""
    )

def match_input(user_in: str) -> bool:
    running = True
    if user_in == "":
        return running

    command, *args = user_in.split()
    match command:
        case "exit":
            running = False
        case "help":
            print(HELP_TEXT)
        case "add":
            if validate_add(args):
                c_item = generate_item(args)
                system.create(c_item)
                print(f"Item added: {c_item}")
            else:
                print("Invalid item")
        case "delete":
            if validate_delete(args):
                system.delete(args[0])
                print("Item deleted")
            else:
                print("Invalid id, no changes made")
        case "read":
            if validate_read(args):
                system.read(args)
            else:
                print("Invalid id")
        case "update": # TODO allow for partial updates, specifically marking as completed.
            if validate_update(args):
                u_item = generate_item(args)
                system.update(u_item.id, u_item)
                print(f"Item updated: {u_item}")
            else:
                print("Invalid id or item")
        case "query":
            if validate_query(args):
                q_items = system.query(args[0], args[1])
                print(f"Items queried: {q_items}")
            else:
                print("Invalid query")
        case "query_all":
            q_items = system.query_all()
            print(f"All items queried: {q_items}")
        case "query_completed":
            q_items = system.query_completed()
            print(f"Completed items queried: {q_items}")
        case "query_not_completed":
            q_items = system.query_not_completed()
            print(f"Not completed items queried: {q_items}")
        case _:
            print("Invalid command")
    return running


if __name__ == "__main__":
    running = True
    while running:
        user_in = input("Enter a command from the following list: \n")
        
        running = match_input(user_in)