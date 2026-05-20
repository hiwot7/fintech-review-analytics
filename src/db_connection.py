import psycopg2


def test_database_connection():
    try:
        # Connect using your local pgAdmin credentials
        connection = psycopg2.connect(
            host="localhost",
            database="fintech_research",
            user="postgres",
            # ⚠️ Replace with the password you used to log into pgAdmin
            password="LibenS28#"
        )

        # Create a cursor object to execute commands
        cursor = connection.cursor()

        # Print PostgreSQL version to verify the link
        cursor.execute("SELECT version();")
        db_version = cursor.fetchone()
        print("🚀 Python successfully connected to PostgreSQL!")
        print(f"Database Version: {db_version[0]}")

        # Close the connection safely
        cursor.close()
        connection.close()
        print("Connection closed cleanly.")

    except Exception as error:
        print(f"❌ Connection failed: {error}")


if __name__ == "__main__":
    test_database_connection()
