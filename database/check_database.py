
from db import DATABASE, get_db_connection, create_table

# Ensure the users table exists
create_table()

print("Database location:", DATABASE)

connection = get_db_connection()

try:
    # Check all existing database tables
    tables = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """).fetchall()

    print("\n========== DATABASE TABLES ==========")

    for table in tables:
        print("-", table["name"])

    # Check users
    print("\n========== USERS ==========")

    users = connection.execute(
        "SELECT id, name, email FROM users"
    ).fetchall()

    print("Total users:", len(users))

    for user in users:
        print(
            f"ID: {user['id']} | "
            f"Name: {user['name']} | "
            f"Email: {user['email']}"
        )

    # Check records in every other table
    print("\n========== TABLE RECORD COUNTS ==========")

    for table in tables:
        table_name = table["name"]

        if table_name == "sqlite_sequence":
            continue

        # Table names come from SQLite's own table list.
        count = connection.execute(
            f'SELECT COUNT(*) FROM "{table_name}"'
        ).fetchone()[0]

        print(f"{table_name}: {count} records")

    print("\nDatabase verification completed!")

finally:
    connection.close()
