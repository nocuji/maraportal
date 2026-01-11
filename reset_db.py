import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'maraportal.settings')
django.setup()

def reset_db():
    with connection.cursor() as cursor:
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        if not tables:
            print("No tables found.")
            return

        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        for table in tables:
            print(f"Dropping table {table[0]}")
            cursor.execute(f"DROP TABLE IF EXISTS `{table[0]}`")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        print("All tables dropped.")

if __name__ == "__main__":
    reset_db()
