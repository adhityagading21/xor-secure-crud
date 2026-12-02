import mysql.connector


# Konfigurasi database
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "xor_secure_crud"
}


# Fungsi koneksi database
def get_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)

        return connection

    except mysql.connector.Error as error:
        print(f"Database connection error: {error}")
        return None