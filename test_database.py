from database import get_connection


connection = get_connection()

if connection:
    print("Database connection successful!")

    cursor = connection.cursor()

    # Menampilkan versi database
    cursor.execute("SELECT VERSION()")

    version = cursor.fetchone()

    print("Database Version:", version[0])

    # Menampilkan database aktif
    cursor.execute("SELECT DATABASE()")

    database = cursor.fetchone()

    print("Current Database:", database[0])

    # Menampilkan tabel
    cursor.execute("SHOW TABLES")

    tables = cursor.fetchall()

    print("\nAvailable Tables:")

    for table in tables:
        print("-", table[0])

    cursor.close()
    connection.close()

else:
    print("Failed to connect to database!")