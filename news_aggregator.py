import requests
import argparse
import json
import sqlite3
import pandas as pd
import os

# 🔹 Fetch News from API
def fetch_news(api_key):
    url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={api_key}"
    response = requests.get(url)
    data = response.json()
    return data.get("articles", [])

# 🔹 Filter News
def filter_news(articles, keyword=None, source=None):
    filtered = []

    for a in articles:
        title = a.get("title", "")
        src = str(a.get("source", {}).get("name", ""))

        if keyword and keyword.lower() not in title.lower():
            continue
        if source and source.lower() not in src.lower():
            continue

        filtered.append({
            "title": title,
            "source": src,
            "date": a.get("publishedAt", "")
        })

    return filtered

# 🔹 Remove Duplicates
def remove_duplicates(articles):
    seen = set()
    unique = []

    for a in articles:
        if a["title"] not in seen:
            unique.append(a)
            seen.add(a["title"])

    return unique

# 🔹 Save JSON
def save_json(data):
    with open("news.json", "w") as f:
        json.dump(data, f, indent=4)

# 🔹 Save SQLite
def save_db(data):
    conn = sqlite3.connect("news.db")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS news (
            title TEXT,
            source TEXT,
            date TEXT
        )
    """)

    for a in data:
        cur.execute("INSERT INTO news VALUES (?, ?, ?)",
                    (a["title"], a["source"], a["date"]))

    conn.commit()
    conn.close()

# 🔹 Export CSV/Excel
def export_files(data):
    df = pd.DataFrame(data)
    df.to_csv("news.csv", index=False)
    df.to_excel("news.xlsx", index=False)

# 🔹 Main Function
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--api_key", required=True, help="NewsAPI Key")
    parser.add_argument("--keyword", help="Filter by keyword")
    parser.add_argument("--source", help="Filter by source")

    args = parser.parse_args()

    print("Fetching news...")
    articles = fetch_news(args.api_key)

    filtered = filter_news(articles, args.keyword, args.source)
    unique = remove_duplicates(filtered)

    save_json(unique)
    save_db(unique)
    export_files(unique)

    print(f"Total articles saved: {len(unique)}")
    print("Files created: news.json, news.db, news.csv, news.xlsx")

# 🔹 Run
if __name__ == "__main__":
    main()