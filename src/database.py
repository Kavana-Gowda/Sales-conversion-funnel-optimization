import sqlite3

def get_connection():
    """
    Returns a connection object to the SQLite database.
    Creates 'crm_medallion.db' in project root if not exists.
    """
    return sqlite3.connect("crm_medallion.db")

# Optional: test connection
if __name__ == "__main__":
    conn = get_connection()
    print("Database connection successful:", conn)
    conn.close()