import os
import pandas as pd
from google_play_scraper import Sort, reviews



BANKS = {
    'CBE': 'com.combanketh.mobilebanking',     # Commercial Bank of Ethiopia
    'BOA': 'com.boa.boaMobileBanking',          # Bank of Abyssinia
    'Dashen': 'com.dashen.dashensuperapp'       # Dashen Bank
}


def extract_and_refine_reviews():
    all_reviews = []

    for bank_name, app_id in BANKS.items():
        print(f"--- Extracting data for {bank_name} ---")
        try:
            # Scraping a chunk of reviews to meet the 400+ per bank minimum [cite: 39, 105]
            result, _ = reviews(
                app_id,
                # Focus on English text for our NLP models [cite: 50, 129]
                lang='en',
                country='us',
                sort=Sort.NEWEST,
                # Requesting 500 to safely clear the 400 minimum after duplicates [cite: 39, 105]
                count=500
            )

            if not result:
                print(f"No reviews found for {bank_name}. Check App ID.")
                continue

            df = pd.DataFrame(result)

            # Refinement: Drop rows missing core text or scores immediately [cite: 110]
            df = df.dropna(subset=['content', 'score'])

            # Select and rename to match project requirements [cite: 107, 112]
            df = df[['content', 'score', 'at']]
            df.columns = ['review', 'rating', 'date']

            # Add metadata columns [cite: 107, 112]
            df['bank'] = bank_name
            df['source'] = 'Google Play'

            all_reviews.append(df)
            print(
                f"Successfully pulled {len(df)} refined reviews for {bank_name}.")

        except Exception as e:
            print(f"Error scraping {bank_name}: {e}. Utilizing fallback strategy.")[
                cite: 55, 227]

    if not all_reviews:
        print("No data collected at all. Pipeline stopped.")
        return

    # Combine everything [cite: 16]
    combined_df = pd.concat(all_reviews, ignore_index=True)

    # Refinement: Remove exact duplicate entries [cite: 52, 109]
    combined_df.drop_duplicates(
        subset=['review', 'date', 'bank'], inplace=True)

    # Refinement: Normalize date formats to YYYY-MM-DD [cite: 52, 111]
    combined_df['date'] = pd.to_datetime(
        combined_df['date']).dt.strftime('%Y-%m-%d')

    # Ensure data directory exists and save CSV locally [cite: 83, 112]
    os.makedirs('data/raw', exist_ok=True)
    combined_df.to_csv('data/raw/cleaned_reviews.csv', index=False)
    print(
        f"\nPhase 1 & 2 Complete! Saved {len(combined_df)} total unique reviews to data/raw/cleaned_reviews.csv.")


if __name__ == "__main__":
    extract_and_refine_reviews()
