import time
import sqlite3
import feedparser
import pandas as pd
from groq import Groq
from fake_news_detector import FakeNewsDetector
from scrap import Scrapper
import check_df
import os
# 🔑 Groq API Client Setup
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("❌ GROQ_API_KEY environment variable not found. Please set it before running.")
groq_client = Groq(api_key=GROQ_API_KEY)

l = []


def read_all_rss_feeds():
    # Streamlined, high-value feeds with duplicates removed
    feeds = {
        "BBC World News": "https://feeds.bbci.co.uk/news/world/rss.xml",
        "Al Jazeera World": "https://www.aljazeera.com/xml/rss/all.xml",
        "The Guardian Home Page": "https://www.theguardian.com/international/rss",
        "Reuters Global Feed": "https://news.google.com/rss/search?q=source:Reuters",
        "CNBC Top Business": "https://search.cnbc.com/rs/search/combinedseo.xml?partnerId=2000&keywords=business",
        "TechCrunch": "https://techcrunch.com/feed/",
        "BBC Science": "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml"
    }

    for feed_name, url in feeds.items():
        print(f"Fetching live news feed from {feed_name}...")
        feed = feedparser.parse(url)
        for entry in feed.entries:
            l.append({
                'source': feed_name,
                'title': entry.get('title', ''),
                'summary': entry.get('summary', ''),
                'link': entry.get('link', ''),
                'published': entry.get('published', '')
            })
    print(f"\n✅ Done! Successfully processed {len(l)} total articles across all feeds.")


if __name__ == "__main__":
    read_all_rss_feeds()
    dff = pd.DataFrame(l)

    print(f"\n🚀 Launching Groq Sequential Engine for Authenticity & Bias Analysis...")
    print("=" * 30 + " LIVE PROCESSING OUTPUT " + "=" * 30)

    results = {}

    for index, row in dff.iterrows():
        row_dict = row.to_dict()

        print(f"\nTitle: {row_dict['title']}")
        print(f"Source: {row_dict['source']}")
        print(row_dict['link'])
        check = check_df.check_df(sql_file_name='news_data.db', article_title=row_dict['title'], table_name='news_analysis_results')
        if check == 'keep article':
            u = Scrapper()
            body = u.scrapper(row_dict['link'])
            # 1. Directly analyze text with our newly biased-aware module
            analysis = FakeNewsDetector(body, groq_client).detect_fake_news()
            bias_label = analysis.get('bias_label')
            bias_score = analysis.get('bias_score')
            # 2. Print out the expanded tracking metrics live
            print(f"Prediction (Fact Check): {analysis.get('label')}")
            print(f"Detected Bias Profile:   {bias_label} (Intensity Score: {bias_score}/5)")
            confidence_val = analysis.get('confidence')
            confidence_display = (confidence_val * 100) if isinstance(confidence_val, (int, float)) else 0
            print(f"Confidence:              {confidence_display:.2f}%")
            print(f"Reasoning Details:       {analysis.get('reason')}")
            print("-" * 80)

            # Attach metrics into our current database data payload object
            analysis_payload = {
                "prediction": analysis.get("label"),
                "bias_label": bias_label,  # String description
                "bias_score": bias_score,  # Numeric value (1-5)
                "confidence": analysis.get("confidence"),
                "reason": analysis.get("reason"),
                "source": row_dict['source'],
                "link": row_dict['link']
            }

            # 3. Assign the payload to your results dictionary using the title as the key
            article_title = row_dict['title']
            results[article_title] = analysis_payload

            # Pacing delay to perfectly protect Groq Free-Tier Rate Limits
            time.sleep(4)
        elif check == 'remove_article':
            pass

    # 3. Assemble and export dataset straight into an automated SQLite pipeline
    if results:
        final_df = pd.DataFrame.from_dict(results, orient='index')
        final_df = final_df.reset_index().rename(columns={'index': 'title'})

        print("\n💾 Writing analytics dataset to SQL storage...")
        conn = sqlite3.connect("news_data.db")

        # if_exists='append' builds the table if missing, and appends new rows on consecutive runs
        final_df.to_sql("news_analysis_results", con=conn, index=False, if_exists="append")
        conn.close()

        print("✅ Completed successfully! Data stored locally inside 'news_data.db'")
    else:
        print("\n⏭️ No new articles were processed (all items already existed in the database). Nothing to save!")