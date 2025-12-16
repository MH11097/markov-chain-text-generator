"""
Script to trim large datasets to optimal size (~200K words).
"""
import os

DATA_DIR = "data/samples"
TARGET_WORDS = 200000  # Target ~200K words per dataset

def trim_dataset(filename, target_words=TARGET_WORDS):
    """Trim a dataset to target word count."""
    filepath = os.path.join(DATA_DIR, filename)
    
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return
    
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    words = content.split()
    original_count = len(words)
    
    if original_count <= target_words:
        print(f"{filename}: {original_count} words (already optimal)")
        return
    
    # Trim to target
    trimmed_words = words[:target_words]
    trimmed_content = " ".join(trimmed_words)
    
    # Backup original
    backup_path = filepath + ".backup"
    if not os.path.exists(backup_path):
        os.rename(filepath, backup_path)
        print(f"Backed up: {backup_path}")
    
    # Write trimmed version
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(trimmed_content)
    
    print(f"{filename}: {original_count:,} → {target_words:,} words (trimmed {original_count - target_words:,})")

def main():
    datasets = [
        "lyrics_nhac_tre.txt",
        "lyrics_tru_tinh.txt", 
        "lyrics_rap_viet.txt",
        "news_general.txt",
        "news_society.txt",
        "news_economy.txt",
    ]
    
    print(f"Trimming datasets to ~{TARGET_WORDS:,} words...\n")
    
    for ds in datasets:
        trim_dataset(ds)
    
    print("\nDone! Backups saved as *.backup files")

if __name__ == "__main__":
    main()
