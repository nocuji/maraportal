import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'maraportal.settings')
django.setup()

def check_table():
    with connection.cursor() as cursor:
        try:
            cursor.execute("SHOW CREATE TABLE membership_branch")
            print(cursor.fetchone()[1])
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    check_table()
