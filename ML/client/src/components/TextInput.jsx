import React, { useState } from 'react';
import Results from './Results';

const API_URL = 'http://localhost:5000/api';

export default function TextInput() {
    const [text, setText] = useState('');
    const [loading, setLoading] = useState(false);
    const [results, setResults] = useState(null);
    const [error, setError] = useState('');

    const handleProcess = async () => {
        if (!text.trim()) return;

        setLoading(true);
        setError('');
        setResults(null);

        try {
            const res = await fetch(`${API_URL}/process-text`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text }),
            });

            const data = await res.json();

            if (!res.ok) {
                setError(data.error || 'Processing failed');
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
                <label>Enter Text (Amharic or English)</label>
                <textarea
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    placeholder="Paste your Amharic or English text here for processing..."
                    rows={8}
                />
            </div>

            <button
                className="btn-primary"
                onClick={handleProcess}
                disabled={loading || !text.trim()}
            >
                {loading ? (
                    <>
                        <span className="spinner" />
                        Processing...
                    </>
                ) : (
                    <>⚡ Process Text</>
                )}
            </button>

            {error && <div className="error-msg">⚠️ {error}</div>}

            <Results data={results} />
        </div>
    );
}
