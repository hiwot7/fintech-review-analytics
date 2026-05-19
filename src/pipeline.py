import os
import pandas as pd
from transformers import pipeline


def run_intelligence_pipeline():
    print("--- Starting Phase 3: Intelligence Pipeline ---")

    csv_path = 'data/raw/cleaned_reviews.csv'
    if not os.path.exists(csv_path):
        print("Error: cleaned_reviews.csv not found. Run scraper.py first.")
        return

    df = pd.read_csv(csv_path)

    print("Loading DistilBERT Transformer Model...")
    sentiment_classifier = pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english"
    )

    labels = []
    scores = []

    print("Analyzing sentiment dynamics across reviews...")
    for text in df['review']:
        truncated_text = str(text)[:512]
        try:
            res = sentiment_classifier(truncated_text)[0]
            labels.append(res['label'].lower())
            scores.append(round(res['score'], 4))
        except:
            labels.append('neutral')
            scores.append(0.5000)

    df['sentiment_label'] = labels
    df['sentiment_score'] = scores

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

    print("Clustering comments into business themes...")
    df['identified_theme'] = df['review'].apply(cluster_theme)

    df.index.name = 'review_id'
    df = df.reset_index()

    df.to_csv('data/raw/processed_reviews.csv', index=False)
    print("Phase 3 Complete! Processed dataset saved successfully.")


if __name__ == "__main__":
    run_intelligence_pipeline()
