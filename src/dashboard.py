import streamlit as st
import pandas as pd
import psycopg2
import matplotlib.pyplot as plt
import seaborn as sns

# Database Credentials
DB_HOST = "localhost"
DB_NAME = "fintech_research"
DB_USER = "postgres"
DB_PASSWORD = "LibenS28#"


def fetch_sentiment_data():
    """Extract processed reviews from PostgreSQL"""
    try:
        conn = psycopg2.connect(
            host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASSWORD)
        # 🌟 Force explicit lowercase alias mappings so Pandas reads them flawlessly
        query = """
            SELECT 
                ticker, 
                headline AS "headline", 
                publication_date AS "publication_date", 
                sentiment_score AS "sentiment_score", 
                sentiment_label AS "sentiment_label" 
            FROM news_sentiment;
        """
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error connecting to database: {e}")
        return pd.DataFrame()


# --- STREAMLIT DASHBOARD UI ---
st.set_page_config(page_title="FinTech Sentiment Dashboard",
                   page_icon="📊", layout="wide")

st.title("📊 FinTech Intelligence & Review Sentiment Dashboard")
st.markdown(
    "Real-time analysis of user sentiments and feedback themes extracted directly from PostgreSQL.")

# Load the data
df = fetch_sentiment_data()

# Quick print to terminal to help us debug if it's still blank
if not df.empty:
    print(
        f"🎉 Successfully loaded {len(df)} rows into the Streamlit dashboard app data-grid!")
df = fetch_sentiment_data()

if not df.empty:
    # --- METRICS BLOCK ---
    st.subheader("📈 Quick Statistics")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Reviews Processed", len(df))
    with col2:
        pos_percentage = (len(
            df[df['sentiment_label'] == 'positive']) / len(df)) * 100 if len(df) > 0 else 0
        st.metric("Positive Feedback", f"{pos_percentage:.1f}%")
    with col3:
        avg_score = df['sentiment_score'].mean()
        st.metric("Average Sentiment Score", f"{avg_score:.2f}")

    st.write("---")

    # --- PLOTS LAYER ---
    left_chart, right_chart = st.columns(2)

    with left_chart:
        st.subheader("✨ Sentiment Distribution")
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.countplot(data=df, x='sentiment_label', palette='viridis', ax=ax)
        ax.set_title("Total Counts per Sentiment Label")
        ax.set_xlabel("Sentiment Category")
        ax.set_ylabel("Count")
        st.pyplot(fig)

    with right_chart:
        st.subheader("📅 Sentiment Trends Over Time")
        fig, ax = plt.subplots(figsize=(6, 4))
        df['Date'] = pd.to_datetime(df['publication_date']).dt.date
        trend_df = df.groupby('Date')['sentiment_score'].mean().reset_index()

        sns.lineplot(data=trend_df, x='Date', y='sentiment_score',
                     marker='o', color='#1f77b4', ax=ax)
        ax.set_title("Average Daily Sentiment Score Tracking")
        plt.xticks(rotation=45)
        st.pyplot(fig)

    # --- RAW DATA MATRIX ---
    st.write("---")
    st.subheader("🔍 Explore Raw Database Records")
    st.dataframe(df, use_container_width=True)

else:
    st.warning(
        "No records found inside the 'news_sentiment' table. Make sure your database ingestion ran successfully!")
