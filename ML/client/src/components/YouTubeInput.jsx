import React, { useState } from 'react';
import Results from './Results';

const API_URL = 'http://localhost:5000/api';

export default function YouTubeInput() {
    const [url, setUrl] = useState('');
    const [apiKey, setApiKey] = useState('');
    const [maxComments, setMaxComments] = useState(50);
    const [loading, setLoading] = useState(false);
    const [results, setResults] = useState(null);
    const [error, setError] = useState('');

    const handleProcess = async () => {
        if (!url.trim() || !apiKey.trim()) return;

        setLoading(true);
        setError('');
        setResults(null);

        try {
            const res = await fetch(`${API_URL}/youtube-comments`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url, apiKey, maxComments: Number(maxComments) }),
            });

            const data = await res.json();

            if (!res.ok) {
                setError(data.error || 'Failed to extract comments');
                return;
            }

            setResults(data);
        } catch (err) {
            setError('Failed to connect to server. Make sure the Flask backend is running.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="glass-card">
            <div className="form-group">
                <label>YouTube Video URL</label>
                <input
                    type="url"
                    value={url}
                    onChange={(e) => setUrl(e.target.value)}
                    placeholder="https://www.youtube.com/watch?v=..."
                />
            </div>

            <div className="form-group">
                <label>YouTube API Key</label>
                <input
                    type="password"
                    value={apiKey}
                    onChange={(e) => setApiKey(e.target.value)}
                    placeholder="Enter your YouTube Data API v3 key"
                />
            </div>

            <div className="form-group">
                <label>Max Comments</label>
                <input
                    type="text"
                    value={maxComments}
                    onChange={(e) => setMaxComments(e.target.value)}
                    placeholder="50"
                    style={{ maxWidth: '160px' }}
                />
            </div>

            <button
                className="btn-primary"
                onClick={handleProcess}
                disabled={loading || !url.trim() || !apiKey.trim()}
            >
                {loading ? (
                    <>
                        <span className="spinner" />
                        Extracting...
                    </>
                ) : (
                    <>🎬 Extract & Analyze</>
                )}
            </button>

            {error && <div className="error-msg">⚠️ {error}</div>}

            <Results data={results} />
        </div>
    );
}
