"""
Script to process vlyrics.csv and news_dataset.json into sample datasets.
"""
import csv
import json
import random

DATA_DIR = "data/samples"

def process_lyrics():
    """Extract lyrics by genre into separate txt files."""
    genres_to_extract = ["nhac-tre", "tru-tinh", "rap-viet"]
    
    # Read all lyrics
    lyrics_by_genre = {g: [] for g in genres_to_extract}
    
    with open(f"{DATA_DIR}/vlyrics.csv", "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            genre = row.get("genre", "")
            lyric = row.get("lyric", "").strip()
            if genre in genres_to_extract and lyric:
                lyrics_by_genre[genre].append(lyric)
    
    # Write to files
    for genre, lyrics in lyrics_by_genre.items():
        filename = f"{DATA_DIR}/lyrics_{genre.replace('-', '_')}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n\n".join(lyrics))
        print(f"Created {filename}: {len(lyrics)} songs, {len(' '.join(lyrics).split())} words")

def process_news():
    """Sample news articles into 3 category-based datasets."""
    # Read first 10000 articles (file is 655MB, too large)
    articles = []
    with open(f"{DATA_DIR}/news_dataset.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        print(f"Total articles in JSON: {len(data)}")
        
        # Sample 3000 random articles for each dataset
        random.seed(42)
        random.shuffle(data)
        
        # Split into 3 parts
        chunk_size = 1000
        datasets = {
            "news_general": data[0:chunk_size],
            "news_society": data[chunk_size:chunk_size*2],
            "news_economy": data[chunk_size*2:chunk_size*3]
        }
        
        for name, articles in datasets.items():
            # Extract content
            texts = [a.get("content", "").strip() for a in articles if a.get("content")]
            
            filename = f"{DATA_DIR}/{name}.txt"
            with open(filename, "w", encoding="utf-8") as f:
                f.write("\n\n".join(texts))
            
            word_count = len(" ".join(texts).split())
            print(f"Created {filename}: {len(texts)} articles, {word_count} words")

if __name__ == "__main__":
    print("=== Processing Lyrics ===")
    process_lyrics()
    print("\n=== Processing News ===")
    process_news()
    print("\nDone!")
