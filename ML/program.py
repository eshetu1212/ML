import re
import os
import sys

# Fix Windows console encoding for Amharic text (Python 3.7+ UTF-8 mode)
if sys.platform == 'win32':
    os.environ['PYTHONUTF8'] = '1'

import nltk
import string
from collections import Counter
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize
from googleapiclient.discovery import build

# ===============================
# DOWNLOAD REQUIRED NLTK DATA
# ===============================
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)

# ===============================
# AMHARIC NLP IMPORTS (Direct to avoid top-level crash)
# ===============================
try:
    from amharicNLP.resources.tokenizer import AmharicWordTokenizer
    from amharicNLP.resources.stopwrod import AmharicStopwordProcessor  # Note: library has typo 'stopwrod'
    from amharicNLP.resources.stemmer import AmharicStemmer
    
    AMH_TOKENIZER = AmharicWordTokenizer()
    AMH_STOPWORDS = AmharicStopwordProcessor()
    AMH_STEMMER = AmharicStemmer()
    AMHARIC_NLP_AVAILABLE = True
except Exception as e:
    AMHARIC_NLP_AVAILABLE = False
    print(f"Warning: amharicNLP not available ({e}). Amharic stemming/stopword removal disabled.")

# ===============================
# AMHARIC STOP WORDS (Fallback list)
# ===============================
AMHARIC_STOP_WORDS_FALLBACK = {
    'እና', 'ነው', 'ናት', 'ናቸው', 'የ', 'ወደ', 'ከ', 'በ', 'ለ',
    'ስለ', 'እንደ', 'ድረስ', 'ጋር', 'ላይ', 'ውስጥ', 'ሆኖ', 'ሆና',
    # ... (keeping the existing list as fallback)
}

def is_amharic(text):
    """Check if text contains Amharic characters (Unicode range 1200-137F)."""
    amharic_chars = sum(1 for ch in text if '\u1200' <= ch <= '\u137F')
    total_alpha = sum(1 for ch in text if ch.isalpha())
    if total_alpha == 0:
        return False
    return (amharic_chars / total_alpha) > 0.3


# ===============================
# TEXT PROCESSING FUNCTION
# ===============================
def process_text(text):
    """
    Performs tokenization, stopword removal, and stemming.
    Handles both Amharic and English text.
    Returns statistics about the processed text.
    """
    amharic_mode = is_amharic(text)

    if amharic_mode and AMHARIC_NLP_AVAILABLE:
        # --- Amharic Processing using library ---
        # Tokenize
        tokens = AMH_TOKENIZER.tokenize(text)

        # Remove punctuation and whitespace-only tokens
        tokens = [w for w in tokens if w.strip() and not all(c in string.punctuation + '።፣፤፥፦' for c in w)]

        # Remove Amharic stop words
        filtered_words = AMH_STOPWORDS.remove(" ".join(tokens))

        # Stem Amharic words
        stemmed_words = [AMH_STEMMER.stemaize(w) for w in filtered_words]
    else:
        # --- English Processing ---
        # Tokenization
        tokens = word_tokenize(text)

        # Lowercase + remove punctuation
        tokens = [word.lower() for word in tokens if word.isalpha()]

        # Remove English stopwords
        stop_words = set(stopwords.words('english'))
        filtered_words = [word for word in tokens if word not in stop_words]

        # Stemming with Porter
        stemmer = PorterStemmer()
        stemmed_words = [stemmer.stem(word) for word in filtered_words]


    # Statistics
    total_words = len(stemmed_words)
    unique_words = sorted(set(stemmed_words))
    word_frequency = Counter(stemmed_words)

    return stemmed_words, total_words, unique_words, word_frequency


# ===============================
# READ TEXT FILE
# ===============================
def read_file(file_path):
    """Reads a text file"""
    with open(file_path, 'r', encoding='utf-8') as file:
        return file.read()


# ===============================
# YOUTUBE URL PARSER
# ===============================
def extract_video_id(url):
    """
    Extracts video ID from various YouTube URL formats:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://www.youtube.com/embed/VIDEO_ID
    """
    patterns = [
        r'(?:v=|\/v\/|youtu\.be\/|\/embed\/)([a-zA-Z0-9_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


# ===============================
# YOUTUBE COMMENT EXTRACTOR
# ===============================
def get_youtube_comments(api_key, video_id, max_comments=100):
    """
    Fetch comments from a YouTube video using YouTube API
    """
    youtube = build("youtube", "v3", developerKey=api_key)

    comments = []
    next_page_token = None

    while len(comments) < max_comments:
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=100,
            pageToken=next_page_token,
            textFormat="plainText"
        )

        response = request.execute()

        for item in response["items"]:
            comment = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
            comments.append(comment)

            if len(comments) >= max_comments:
                break

        next_page_token = response.get("nextPageToken")

        if not next_page_token:
            break

    return comments


# ===============================
# DISPLAY STATISTICS
# ===============================
def print_statistics(total_words, unique_words, word_frequency):
    print("\n========== TEXT STATISTICS ==========")
    print("Total Words:", total_words)
    print("Unique Words Count:", len(unique_words))

    print("\n--- Unique Words List ---")
    for i, word in enumerate(unique_words, 1):
        print(f"  {i}. {word}")

    print("\nTop 10 Most Frequent Words:")
    for word, freq in word_frequency.most_common(10):
        print(f"  {word} : {freq}")


# ===============================
# MAIN PROGRAM
# ===============================
def main():
    print("====== TEXT PROCESSING PROGRAM ======\n")

    # -------------------------
    # PART 1: TEXT FILE ANALYSIS
    # -------------------------
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = input("Enter the path to a text file (or press Enter for default): ").strip()
        if not file_path:
            file_path = "C:/Users/tina/Desktop/ML/amharic_doc.txt"

    try:
        text = read_file(file_path)
        stemmed_words, total_words, unique_words, word_frequency = process_text(text)

        print(f"File '{file_path}' processed successfully.")
        print(f"Detected language: {'Amharic' if is_amharic(text) else 'English'}")
        print_statistics(total_words, unique_words, word_frequency)
        print("\nAll stemmed words:")
        print(stemmed_words)

    except FileNotFoundError:
        print(f"File not found: {file_path}")

    # -------------------------
    # PART 2: YOUTUBE COMMENTS
    # -------------------------
    print("\n====== YOUTUBE COMMENT EXTRACTION ======")

    choice = input("Do you want to extract YouTube comments? (y/n): ")

    if choice.lower() == "y":
        api_key = input("Enter your YouTube API key: ").strip()
        video_url = input("Enter the YouTube video URL: ").strip()

        video_id = extract_video_id(video_url)
        if not video_id:
            print("Invalid YouTube URL. Could not extract video ID.")
            return

        print(f"Extracted Video ID: {video_id}")

        try:
            comments = get_youtube_comments(api_key, video_id, 50)

            print(f"\nTotal Comments Extracted: {len(comments)}\n")
            for i, comment in enumerate(comments, start=1):
                print(f"{i}. {comment}")

            # Analyze comments
            all_comments = " ".join(comments)
            stemmed_words, total_words, unique_words, word_frequency = process_text(all_comments)

            print("\n====== COMMENT TEXT ANALYSIS ======")
            print_statistics(total_words, unique_words, word_frequency)

        except Exception as e:
            print(f"Error extracting comments: {e}")


# ===============================
# RUN PROGRAM
# ===============================
if __name__ == "__main__":
    main()