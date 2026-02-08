## Kafka Servers

# TODO - Start from Project Home
    All files in kafka_server should work when run from project home
# TODO - Interface
    Create an interface to monitor and control the kafka server
    Should go under admin
    Should be able to see server status, view logs, view queued events, and start and restart the server

## Database

# TODO - Database control
    Create an interface to view and monitor the database.
    Should be able to view various tables and restart the database

# TODO - Test Database
    Create a program to load hardcoded information like state gov structure into the database. Should be able to inject into a new database and correct an onld one

# TODO - Remove bill Guid
    Remove bill guid and replace bill action id with primary keys for bill + the 
    bills guid according to the relevant government

# TODO - Reorganize Bill information
    bill_actions and bills should go in the same subfolder with a single file per class. Might need a further subfolder for different types of bill actions

# TODO - Reevaluate Governemnt Structure
    Does a government need to be an entity in the table or can it be relegated to a field



