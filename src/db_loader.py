import os
import pandas as pd
import psycopg2

# Database Configuration Details
DB_HOST = "localhost"
DB_NAME = "fintech_research"
DB_USER = "postgres"
# ⚠️ Use your actual pgAdmin password here
DB_PASSWORD = "LibenS28#"


def load_news_csv_to_postgres(csv_file_path):
    if not os.path.exists(csv_file_path):
        print(f"❌ Error: The file at {csv_file_path} was not found.")
        return

    print(f"📖 Reading data from {csv_file_path}...")
    df = pd.read_csv(csv_file_path)

    try:
        connection = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = connection.cursor()

        # This SQL points to our Postgres columns
        insert_query = """
        INSERT INTO news_sentiment (ticker, headline, publication_date, sentiment_score, sentiment_label)
        VALUES (%s, %s, %s, %s, %s);
        """

        print("🚀 Starting database ingestion...")
        success_count = 0

        for index, row in df.iterrows():
            try:
                # ✅ FIXED: Now matching your exact CSV headers precisely
                ticker = row['ticker']
                # CSV has 'Headline' capitalized
                headline = row['Headline']
                # CSV uses 'Date' instead of 'publication_date'
                pub_date = row['Date']

                try:
                    score = float(row['sentiment_score'])
                except (ValueError, TypeError):
                    score = 0.0

                label = row['sentiment_label']

                # Execute the database insertion row by row
                cursor.execute(
                    insert_query, (ticker, headline, pub_date, score, label))
                success_count += 1

            except Exception as row_error:
                print(
                    f"⚠️ Skipping row {index} due to data issue: {row_error}")
                continue

        connection.commit()
        print(
            f"\n✅ Success! Loaded {success_count} rows cleanly into 'news_sentiment'.")

        cursor.close()
        connection.close()

    except Exception as db_error:
        print(f"❌ Database connection error: {db_error}")


if __name__ == "__main__":
    # Point this to your exact file location
    target_csv = "data/raw_news_sentiment.csv"
    load_news_csv_to_postgres(target_csv)
