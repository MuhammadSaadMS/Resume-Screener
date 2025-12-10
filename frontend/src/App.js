import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Container, Card, Form, Button, Alert, Spinner } from 'react-bootstrap';
import 'bootstrap/dist/css/bootstrap.min.css';
import './App.css';

function App() {
  const [jobDescription, setJobDescription] = useState('');
  const [resumeFile, setResumeFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const canvasRef = useRef(null);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file && file.type === 'application/pdf') {
      setResumeFile(file);
      setError(null);
    } else {
      setResumeFile(null);
      setError('Please select a valid PDF file');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validation
    if (!jobDescription.trim()) {
      setError('Please enter a job description');
      return;
    }
    
    if (!resumeFile) {
      setError('Please upload a resume PDF file');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      // Create FormData
      const formData = new FormData();
      formData.append('resume_file', resumeFile);
      formData.append('job_description', jobDescription);

      // Make API request
      const response = await axios.post(
        'http://localhost:5001/api/screen-resume',
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      );

      setResult(response.data);
    } catch (err) {
      console.error('API Error:', err);
      setError(
        err.response?.data?.error || 
        'Failed to connect to backend. Please ensure the API server is running on http://localhost:5001'
      );
    } finally {
      setLoading(false);
    }
  };

  // Draw analog score meter
  useEffect(() => {
    if (result && canvasRef.current) {
      const canvas = canvasRef.current;
      const ctx = canvas.getContext('2d');
      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2 + 20;
      const radius = 80;

      // Clear canvas
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      // Get score (0-100)
      const score = result.match_percentage 
        ? parseFloat(result.match_percentage) 
        : (result.match_score * 100);

      // Draw background arc
      ctx.beginPath();
      ctx.arc(centerX, centerY, radius, Math.PI, 2 * Math.PI, false);
      ctx.lineWidth = 15;
      ctx.strokeStyle = '#e0e0e0';
      ctx.stroke();

      // Draw score arc
      const scoreAngle = Math.PI + (score / 100) * Math.PI;
      const gradient = ctx.createLinearGradient(0, 0, canvas.width, 0);
      gradient.addColorStop(0, '#ff4757');
      gradient.addColorStop(0.5, '#ffa502');
      gradient.addColorStop(1, '#26de81');
      
      ctx.beginPath();
      ctx.arc(centerX, centerY, radius, Math.PI, scoreAngle, false);
      ctx.lineWidth = 15;
      ctx.strokeStyle = gradient;
      ctx.lineCap = 'round';
      ctx.stroke();

      // Draw needle
      const needleAngle = Math.PI + (score / 100) * Math.PI;
      const needleLength = radius - 10;
      ctx.beginPath();
      ctx.moveTo(centerX, centerY);
      ctx.lineTo(
        centerX + needleLength * Math.cos(needleAngle),
        centerY + needleLength * Math.sin(needleAngle)
      );
      ctx.lineWidth = 3;
      ctx.strokeStyle = '#2c3e50';
      ctx.stroke();

      // Draw center circle
      ctx.beginPath();
      ctx.arc(centerX, centerY, 8, 0, 2 * Math.PI);
      ctx.fillStyle = '#2c3e50';
      ctx.fill();

      // Draw score text
      ctx.font = 'bold 32px Arial';
      ctx.fillStyle = '#2c3e50';
      ctx.textAlign = 'center';
      ctx.fillText(`${score.toFixed(0)}`, centerX, centerY + 50);

      // Draw "out of 100" text
      ctx.font = '14px Arial';
      ctx.fillStyle = '#7f8c8d';
      ctx.fillText('/100', centerX, centerY + 70);
    }
  }, [result]);

  return (
    <div className="App">
      {/* Header */}
      <header className="app-header">
        <Container>
          <div className="navbar">
            <div className="navbar-brand">
              <img src="/logo.png" alt="ResuMatch AI Logo" className="brand-logo" />
              <span className="brand-name">ResuMatch AI</span>
            </div>
            <div className="navbar-tagline">
              Is your resume good enough? Let's check it out
            </div>
          </div>
        </Container>
      </header>

      {/* Hero Section */}
      <section className="hero-section">
        <Container>
          <div className="hero-content">
            <div className="hero-left">

              {/* Upload Card */}
              <div className="upload-card">
                <Form onSubmit={handleSubmit}>
                  <div className="upload-zone">
                    <p className="upload-instruction">
                      Drop your resume here or choose a file.
                      <br />
                      <span className="file-requirements">PDF & DOCX only. Max 2MB file size.</span>
                    </p>
                    <input
                      type="file"
                      id="resume-upload"
                      accept=".pdf,.docx"
                      onChange={handleFileChange}
                      disabled={loading}
                      style={{ display: 'none' }}
                    />
                    <label htmlFor="resume-upload" className="btn-upload">
                      Upload Your Resume
                    </label>
                    {resumeFile && (
                      <p className="file-selected">
                        ✓ Selected: {resumeFile.name}
                      </p>
                    )}
                    <p className="privacy-note">
                      🔒 Privacy guaranteed
                    </p>
                  </div>

                  <Form.Group className="mt-3">
                    <Form.Control
                      as="textarea"
                      rows={3}
                      placeholder="Enter job description (optional for better matching)..."
                      value={jobDescription}
                      onChange={(e) => setJobDescription(e.target.value)}
                      disabled={loading}
                      className="job-input"
                    />
                  </Form.Group>

                  {error && (
                    <Alert variant="danger" dismissible onClose={() => setError(null)} className="mt-3">
                      {error}
                    </Alert>
                  )}

                  <Button
                    type="submit"
                    className="btn-analyze mt-3"
                    disabled={loading || !resumeFile}
                  >
                    {loading ? (
                      <>
                        <Spinner
                          as="span"
                          animation="border"
                          size="sm"
                          className="me-2"
                        />
                        Analyzing...
                      </>
                    ) : (
                      'Analyze Resume'
                    )}
                  </Button>
                </Form>
              </div>
            </div>

            {/* Score Display */}
            <div className="hero-right">
              {result ? (
                <div className="score-card">
                  <div className="score-header">
                    <img src="/logo.png" alt="ResuMatch AI" className="score-logo" />
                  </div>
                  <h3 className="score-title">Resume Score</h3>
                  <div className="score-meter">
                    <canvas ref={canvasRef} width="200" height="180"></canvas>
                  </div>
                  
                  {/* Raw Data Section */}
                  <div className="score-details">
                    <div className="detail-section">
                      <div className="detail-header">📊 ANALYSIS DETAILS</div>
                      <div className="detail-items">
                        <div className="detail-item">
                          <span className="detail-label">Match Score:</span>
                          <span className="detail-value">
                            {result.match_percentage || `${(result.match_score * 100).toFixed(1)}%`}
                          </span>
                        </div>
                        {result.details?.ai_similarity_score !== undefined && (
                          <div className="detail-item">
                            <span className="detail-label">AI Similarity:</span>
                            <span className="detail-value">
                              {(result.details.ai_similarity_score * 100).toFixed(1)}%
                            </span>
                          </div>
                        )}
                        {result.details?.resume_length !== undefined && (
                          <div className="detail-item">
                            <span className="detail-label">Resume Length:</span>
                            <span className="detail-value">
                              {result.details.resume_length} chars
                            </span>
                          </div>
                        )}
                        {result.details?.status && (
                          <div className="detail-item">
                            <span className="detail-label">Status:</span>
                            <span className={`status-badge ${result.details.status.toLowerCase()}`}>
                              {result.details.status}
                            </span>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="score-preview">
                  <div className="preview-card">
                    <div className="preview-header">
                      <img src="/logo.png" alt="ResuMatch AI" className="score-logo" />
                    </div>
                    <h3 className="score-title">Resume Score</h3>
                    <div className="preview-score">?</div>
                    <p className="preview-issues">Upload resume to analyze</p>
                    <div className="preview-sections">
                      <div className="section-bar content">AI MATCHING</div>
                      <div className="section-bar format">CONTENT QUALITY</div>
                      <div className="section-bar style">JOB COMPATIBILITY</div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </Container>
      </section>

      {/* Footer */}
      <footer className="app-footer">
        <Container>
          <p>© 2025 ResuMatch AI | Powered by Advanced Machine Learning</p>
        </Container>
      </footer>
    </div>
  );
}

export default App;
