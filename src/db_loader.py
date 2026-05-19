import pandas as pd
import psycopg2


def load_to_postgresql():
    print("--- Starting Phase 4: Database Storage ---")

    # Database connection parameters - change 'your_password' to your real superuser password!
    conn_params = {
        "dbname": "bank_reviews",
        "user": "postgres",
        "password": "your_password",  # The password you noted down during installation
        "host": "localhost",
        "port": "5432"
    }

    try:
        conn = psycopg2.connect(**conn_params)
        cursor = conn.cursor()
        print("Connected to PostgreSQL successfully.")
    except Exception as e:
        print(f"Database connection failed: {e}")
        return

    # 1. Create Schema Tables [cite: 157, 166]
    create_banks_table = """
    CREATE TABLE IF NOT EXISTS banks (
        bank_id SERIAL PRIMARY KEY,
        bank_name VARCHAR(100) UNIQUE NOT NULL
    );
    """

    create_reviews_table = """
    CREATE TABLE IF NOT EXISTS reviews (
        review_id INT PRIMARY KEY,
        bank_name VARCHAR(100),
        review_text TEXT,
        rating INT,
        review_date DATE,
        sentiment_label VARCHAR(20),
        sentiment_score NUMERIC(5,4),
        identified_theme VARCHAR(50),
        source VARCHAR(50)
    );
    """

    cursor.execute(create_banks_table)
    cursor.execute(create_reviews_table)
    conn.commit()

    # Populate the reference Metadata Table [cite: 158, 163]
    for bank in ['CBE', 'BOA', 'Dashen']:
        cursor.execute(
            "INSERT INTO banks (bank_name) VALUES (%s) ON CONFLICT DO NOTHING;", (bank,))
    conn.commit()

    # 2. Load and Stream Cleaned Data into Database [cite: 163]
    try:
        df = pd.read_csv('data/raw/processed_reviews.csv')
    except FileNotFoundError:
        print("Error: processed_reviews.csv missing. Run pipeline.py first.")
        return

    print(f"Inserting {len(df)} records into PostgreSQL table 'reviews'...")

    insert_query = """
    INSERT INTO reviews (review_id, bank_name, review_text, rating, review_date, sentiment_label, sentiment_score, identified_theme, source)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (review_id) DO NOTHING;
    """

    for _, row in df.iterrows():
        cursor.execute(insert_query, (
            int(row['review_id']),
            row['bank'],
            row['review'],
            int(row['rating']),
            row['date'],
            row['sentiment_label'],
            float(row['sentiment_score']),
            row['identified_theme'],
            row['source']
        ))

    conn.commit()

    # Verification query metrics to prove data engineering integrity [cite: 164, 173]
    cursor.execute(
        "SELECT bank_name, COUNT(*), ROUND(AVG(rating), 2) FROM reviews GROUP BY bank_name;")
    rows = cursor.fetchall()
    print("\n--- Database Verification Checks ---")[cite: 164]
    for r in rows:
        print(
            f"Bank: {r[0]} | Total Logged Reviews: {r[1]} | Calculated Avg Rating: {r[2]}")

    cursor.close()
    conn.close()
    print("\nDatabase Storage Phase Executed Perfectly.")


if __name__ == "__main__":
    load_to_postgresql()
