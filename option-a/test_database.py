from src.database import get_connection, create_tables

create_tables()

connection = get_connection()

tables = connection.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
).fetchall()

print("Daftar tabel:", tables)

connection.close()

print("Database dan tabel berhasil dibuat!")