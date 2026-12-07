import mysql.connector
from config import Config

class Database:
    def __init__(self):
        self.connection = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DB
        )
        self.cursor = self.connection.cursor(dictionary=True)

    def create_user(self, email, password, google_id=None):
        query = """
        INSERT INTO users (email, password, google_id)
        VALUES (%s, %s, %s)
        """
        self.cursor.execute(query, (email, password or '', google_id))
        self.connection.commit()

    def get_user_by_email(self, email):
        self.cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        return self.cursor.fetchone()

    def close(self):
        self.cursor.close()
        self.connection.close()