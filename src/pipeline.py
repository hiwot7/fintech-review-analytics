import os
import pandas as pd
from transformers import pipeline
from datetime import datetime


def run_intelligence_pipeline():
    print("--- Starting Phase 3: Intelligence Pipeline ---")

    # 1. Verify input file existence
    csv_path = 'data/raw/cleaned_reviews.csv'
    if not os.path.exists(csv_path):
        print(f"❌ Error: {csv_path} not found. Run your scraper first.")
        return

    print(f"📖 Reading raw dataset from: {csv_path}")
    df = pd.read_csv(csv_path)

    # 2. Initialize the Transformer Model
    print("🤖 Loading DistilBERT Transformer Model...")
    sentiment_classifier = pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english"
    )

    labels = []
    scores = []

    # 3. Process Reviews and Infer Sentiment Dynamics
    print("🧠 Analyzing sentiment dynamics across reviews (this might take a moment)...")
    for text in df['review']:
        # Truncate text to 512 tokens to prevent model context window crashes
        truncated_text = str(text)[:512]
        try:
            res = sentiment_classifier(truncated_text)[0]
            labels.append(res['label'].lower())
            scores.append(round(res['score'], 4))
        except Exception as e:
            # Fallback values if text tokenization fails
            labels.append('neutral')
            scores.append(0.5000)

    # Assign raw inference metrics back to data frame
    df['sentiment_label'] = labels
    df['sentiment_score'] = scores

    # 4. Cluster Comments into Business Strategic Themes
    def cluster_theme(text):
        text = str(text).lower()
        if any(w in text for w in ['login', 'log in', 'password', 'otp', 'code', 'error', 'unable']):
            return 'Account Access Issues'
        elif any(w in text for w in ['slow', 'loading', 'transfer', 'wait', 'pending', 'fail', 'crash']):
            return 'Transaction Performance'
        elif any(w in text for w in ['ui', 'interface', 'design', 'look', 'beautiful', 'clean', 'update']):
            return 'UI & Design'
        elif any(w in text for w in ['support', 'call', 'customer', 'service', 'help', 'respond']):
            return 'Customer Support'
        else:
            return 'General Feedback'

    print("📊 Clustering comments into business themes...")
    df['identified_theme'] = df['review'].apply(cluster_theme)

    # 5. Database Alignment & Formatting Layer
    print("⚙️ Formatting DataFrame columns for PostgreSQL structural mapping...")

    # Rename 'review' text column to 'Headline' and 'date' to 'Date' to match db_loader.py keys
    df = df.rename(columns={'review': 'Headline', 'date': 'Date'})

    # Inject missing fallback parameters if they do not exist in your raw scraped records
    if 'ticker' not in df.columns:
        # Standard placeholder identifier for your asset mapping
        df['ticker'] = 'FINTECH'

    if 'Date' not in df.columns:
        # Fallback timestamp generation if source metadata lacks chronological data
        df['Date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # Ensure output destination target path directory exists safely
    os.makedirs('data', exist_ok=True)

    # 6. Save Formatted Output
    output_path = 'data/raw_news_sentiment.csv'
    df.to_csv(output_path, index=False)

    print("\n========================================================")
    print(f"🎉 Phase 3 Complete! Processed dataset saved successfully.")
    print(f"📍 Location: {output_path}")
    print("========================================================")


if __name__ == "__main__":
    run_intelligence_pipeline()
