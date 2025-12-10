import React from 'react';
import { FiCheckCircle, FiAlertCircle, FiTrendingUp } from 'react-icons/fi';
import './Results.css';

function Results({ results, isBatch }) {
  if (isBatch) {
    return <BatchResults results={results.results} />;
  }

  return <SingleResult result={results} />;
}

function SingleResult({ result }) {
  const getScoreColor = (score) => {
    if (score >= 0.8) return '#4caf50';
    if (score >= 0.6) return '#ff9800';
    return '#f44336';
  };

  const getConfidenceIcon = (confidence) => {
    if (confidence === 'high') return <FiCheckCircle color="#4caf50" />;
    if (confidence === 'medium') return <FiAlertCircle color="#ff9800" />;
    return <FiAlertCircle color="#f44336" />;
  };

  const scoreColor = getScoreColor(result.match_score);

  return (
    <div className="results-container">
      <div className="result-header">
        <h2>Screening Results</h2>
      </div>

      <div className="score-display">
        <div className="score-circle" style={{ borderColor: scoreColor }}>
          <span className="score-value" style={{ color: scoreColor }}>
            {result.match_percentage}
          </span>
          <span className="score-label">Match Score</span>
        </div>

        <div className="score-details">
          <div className="detail-item">
            <span className="detail-label">Confidence:</span>
            <span className="detail-value">
              {getConfidenceIcon(result.confidence)}
              {result.confidence.toUpperCase()}
            </span>
          </div>
        </div>
      </div>

      <div className="feedback-section">
        <h3><FiTrendingUp /> Feedback</h3>
        <p className="feedback-text">{result.feedback}</p>
      </div>

      {result.resume_preview && (
        <div className="preview-section">
          <h3>Resume Preview</h3>
          <div className="preview-text">
            {result.resume_preview}
          </div>
        </div>
      )}
    </div>
  );
}

function BatchResults({ results }) {
  const getScoreClass = (score) => {
    if (score >= 0.8) return 'score-high';
    if (score >= 0.6) return 'score-medium';
    return 'score-low';
  };

  return (
    <div className="results-container">
      <div className="result-header">
        <h2>Batch Screening Results</h2>
        <p className="result-count">{results.length} resumes screened</p>
      </div>

      <div className="batch-table">
        <table>
          <thead>
            <tr>
              <th>Rank</th>
              <th>Filename</th>
              <th>Match Score</th>
              <th>Rating</th>
            </tr>
          </thead>
          <tbody>
            {results.map((result, index) => (
              <tr key={index}>
                <td className="rank-cell">#{index + 1}</td>
                <td className="filename-cell">{result.filename}</td>
                <td className="score-cell">
                  <span className={`score-badge ${getScoreClass(result.match_score)}`}>
                    {result.match_percentage}
                  </span>
                </td>
                <td className="rating-cell">
                  <div className="rating-bar">
                    <div
                      className="rating-fill"
                      style={{
                        width: `${result.match_score * 100}%`,
                        background: result.match_score >= 0.8 ? '#4caf50' : 
                                  result.match_score >= 0.6 ? '#ff9800' : '#f44336'
                      }}
                    ></div>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="batch-summary">
        <div className="summary-item">
          <span className="summary-label">Average Score:</span>
          <span className="summary-value">
            {(results.reduce((acc, r) => acc + r.match_score, 0) / results.length * 100).toFixed(1)}%
          </span>
        </div>
        <div className="summary-item">
          <span className="summary-label">Strong Matches:</span>
          <span className="summary-value">
            {results.filter(r => r.match_score >= 0.8).length}
          </span>
        </div>
        <div className="summary-item">
          <span className="summary-label">Good Matches:</span>
          <span className="summary-value">
            {results.filter(r => r.match_score >= 0.6 && r.match_score < 0.8).length}
          </span>
        </div>
      </div>
    </div>
  );
}

export default Results;
