1) Define schema for database
    id
    taskName
    StartDate
    CreationTime
    DueDate
    completed
    status
    Notes
2) Define how the application interacts with the database (i.e. make interfaces to verify functionality)
    The Operations:
        INSERT: Inserts an arguement which conforms to the schema, into the database, auto id always
        DEL: Removes an item, denoted with its id, from the database, if it exists, if not error gracefully.
        READ: Outputs the values of a given item, denoted by id, if it exists, if not error gracefully.
        UPDATE: Modifies a given id if it exists, otherwise, error gracefully. If it exists, display the fields that may be modified, and their current values. Using an assignment statement a user may replace values one at a time, and exit+save when done, or undo changes.
        QUERY: Initially will only allow displaying items with ids within a range (two arguements)
3) Implement the database
    Use local SQL, then input the schema, figure out how to connect it to code using sqlite3 (New knowledge required)
4) Implement the system facing interaction
    (TESTS FIRST, this is the heart that connects everything, it has to work exactly as expected)
    Implement the interface methods, link everything together
5) Implement the user facing interaction (cmd module)
    V1: CLI that behaves as follows:
        1. User starts the application through a .py file
        2. User is given a prompt for input, able to receieve help for what valid input is
        3. Function kind of like the python interpreter I guess (not exactly sure)

Important Definitions:
    error gracefully: Make no changes in the database, restore program state to before the user gave any input.

Constraints:
    DATES: due date is after or the same as startdate, YYYY-MM-DD
    id: Automatically assigned for simplicity
    taskName: Non-empty