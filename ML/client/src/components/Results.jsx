import React from 'react';

export default function Results({ data }) {
  if (!data) return null;

  const maxFreq = data.topWords?.[0]?.count || 1;

  return (
    <div className="results-container">
      <div className="results-header">
        <h2>📊 Analysis Results</h2>
        <span className="language-badge">
          🌐 {data.language}
        </span>
      </div>

      {/* Stats Grid */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-value">{data.totalWords}</div>
          <div className="stat-label">Total Words</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{data.uniqueWordsCount}</div>
          <div className="stat-label">Unique Words</div>
        </div>
        {data.commentsCount !== undefined && (
          <div className="stat-card">
            <div className="stat-value">{data.commentsCount}</div>
            <div className="stat-label">Comments</div>
          </div>
        )}
        {data.filename && (
          <div className="stat-card">
            <div className="stat-value" style={{ fontSize: '0.9rem' }}>
              {data.filename}
            </div>
            <div className="stat-label">Source File</div>
          </div>
        )}
      </div>

      {/* Top Words Frequency */}
      {data.topWords && data.topWords.length > 0 && (
        <>
          <h3 className="section-title">🔥 Top Frequent Words</h3>
          <table className="freq-table">
            <thead>
              <tr>
                <th>#</th>
                <th>Word</th>
                <th>Count</th>
                <th>Frequency</th>
              </tr>
            </thead>
            <tbody>
              {data.topWords.map((item, i) => (
                <tr key={i}>
                  <td className="rank">{i + 1}</td>
                  <td className="word-cell">{item.word}</td>
                  <td>{item.count}</td>
                  <td style={{ width: '35%' }}>
                    <div className="freq-bar-bg">
                      <div
                        className="freq-bar"
                        style={{ width: `${(item.count / maxFreq) * 100}%` }}
                      />
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}

      {/* Unique Words */}
      {data.uniqueWords && data.uniqueWords.length > 0 && (
        <>
          <h3 className="section-title">
            ✨ Unique Words ({data.uniqueWordsCount})
          </h3>
          <div className="unique-words-grid">
            {data.uniqueWords.map((word, i) => (
              <span key={i} className="word-chip">{word}</span>
            ))}
          </div>
        </>
      )}

      {/* Comments List */}
      {data.comments && data.comments.length > 0 && (
        <>
          <h3 className="section-title">💬 Extracted Comments</h3>
          <div className="comments-list">
            {data.comments.map((comment, i) => (
              <div key={i} className="comment-item">
                <span className="comment-num">{i + 1}.</span>
                {comment}
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
