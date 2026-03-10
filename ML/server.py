"""
Flask API backend for the Amharic/English Text Processing application.
Provides REST endpoints for the React frontend.
"""

import os
import sys

# Fix Windows console encoding for Amharic text (Python 3.7+ UTF-8 mode)
if sys.platform == 'win32':
    os.environ['PYTHONUTF8'] = '1'

import tempfile
from flask import Flask, request, jsonify
from flask_cors import CORS
from program import process_text, read_file, get_youtube_comments, extract_video_id, is_amharic

app = Flask(__name__)
CORS(app)


@app.route('/api/process-text', methods=['POST'])
def api_process_text():
    """Process raw text input."""
    data = request.get_json()
    text = data.get('text', '')

    if not text.strip():
        return jsonify({'error': 'No text provided'}), 400

    try:
        stemmed_words, total_words, unique_words, word_frequency = process_text(text)

        return jsonify({
            'success': True,
            'language': 'Amharic' if is_amharic(text) else 'English',
            'totalWords': total_words,
            'uniqueWordsCount': len(unique_words),
            'uniqueWords': unique_words,
            'stemmedWords': stemmed_words,
            'topWords': [{'word': w, 'count': c} for w, c in word_frequency.most_common(20)],
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/process-file', methods=['POST'])
def api_process_file():
    """Process an uploaded text file."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    try:
        # Save to temp file and read
        suffix = os.path.splitext(file.filename)[1] or '.txt'
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix, mode='wb') as tmp:
            file.save(tmp)
            tmp_path = tmp.name

        text = read_file(tmp_path)
        os.unlink(tmp_path)  # Clean up

        stemmed_words, total_words, unique_words, word_frequency = process_text(text)

        return jsonify({
            'success': True,
            'filename': file.filename,
            'language': 'Amharic' if is_amharic(text) else 'English',
            'totalWords': total_words,
            'uniqueWordsCount': len(unique_words),
            'uniqueWords': unique_words,
            'stemmedWords': stemmed_words,
            'topWords': [{'word': w, 'count': c} for w, c in word_frequency.most_common(20)],
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/youtube-comments', methods=['POST'])
def api_youtube_comments():
    """Extract and process YouTube video comments."""
    data = request.get_json()
    url = data.get('url', '')
    api_key = data.get('apiKey', '')
    max_comments = data.get('maxComments', 50)

    if not url.strip():
        return jsonify({'error': 'No YouTube URL provided'}), 400
    if not api_key.strip():
        return jsonify({'error': 'No API key provided'}), 400

    video_id = extract_video_id(url)
    if not video_id:
        return jsonify({'error': 'Invalid YouTube URL. Could not extract video ID.'}), 400

    try:
        comments = get_youtube_comments(api_key, video_id, max_comments)
        all_comments_text = " ".join(comments)

        stemmed_words, total_words, unique_words, word_frequency = process_text(all_comments_text)

        return jsonify({
            'success': True,
            'videoId': video_id,
            'language': 'Amharic' if is_amharic(all_comments_text) else 'English',
            'commentsCount': len(comments),
            'comments': comments[:100],  # Limit to 100 for response size
            'totalWords': total_words,
            'uniqueWordsCount': len(unique_words),
            'uniqueWords': unique_words,
            'stemmedWords': stemmed_words,
            'topWords': [{'word': w, 'count': c} for w, c in word_frequency.most_common(20)],
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("Starting Flask API server on http://localhost:5000")
    app.run(debug=True, port=5000)
