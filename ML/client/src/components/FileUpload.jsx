import React, { useState, useRef } from 'react';
import Results from './Results';

const API_URL = 'http://localhost:5000/api';

export default function FileUpload() {
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [results, setResults] = useState(null);
    const [error, setError] = useState('');
    const [dragover, setDragover] = useState(false);
    const inputRef = useRef(null);

    const handleFile = (f) => {
        if (f) {
            setFile(f);
            setError('');
            setResults(null);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setDragover(false);
        const f = e.dataTransfer.files[0];
        handleFile(f);
    };

    const handleProcess = async () => {
        if (!file) return;

        setLoading(true);
        setError('');
        setResults(null);

        const formData = new FormData();
        formData.append('file', file);

        try {
            const res = await fetch(`${API_URL}/process-file`, {
                method: 'POST',
                body: formData,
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
                <label>Upload Text File</label>
                <div
                    className={`file-drop-zone ${dragover ? 'dragover' : ''}`}
                    onDragOver={(e) => { e.preventDefault(); setDragover(true); }}
                    onDragLeave={() => setDragover(false)}
                    onDrop={handleDrop}
                    onClick={() => inputRef.current?.click()}
                >
                    <span className="drop-icon">📄</span>
                    <p>
                        {file
                            ? <span className="file-name">{file.name}</span>
                            : 'Drag & drop a text file here, or click to browse'
                        }
                    </p>
                    <input
                        ref={inputRef}
                        type="file"
                        accept=".txt,.text,.csv,.md"
                        onChange={(e) => handleFile(e.target.files[0])}
                    />
                </div>
            </div>

            <button
                className="btn-primary"
                onClick={handleProcess}
                disabled={loading || !file}
            >
                {loading ? (
                    <>
                        <span className="spinner" />
                        Processing...
                    </>
                ) : (
                    <>📂 Process File</>
                )}
            </button>

            {error && <div className="error-msg">⚠️ {error}</div>}

            <Results data={results} />
        </div>
    );
}
