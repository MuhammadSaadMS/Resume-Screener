import React, { useState } from 'react';
import axios from 'axios';
import { Container, Card, Form, Button, Alert, Spinner, Badge } from 'react-bootstrap';
import 'bootstrap/dist/css/bootstrap.min.css';
import './App.css';

function App() {
  const [jobDescription, setJobDescription] = useState('');
  const [resumeFile, setResumeFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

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

  const getStatusBadge = (status) => {
    if (!status) return null;
    
    const statusLower = status.toLowerCase();
    let variant = 'secondary';
    
    if (statusLower.includes('high')) {
      variant = 'success';
    } else if (statusLower.includes('medium')) {
      variant = 'warning';
    } else if (statusLower.includes('low')) {
      variant = 'danger';
    }
    
    return <Badge bg={variant} className="fs-5">{status}</Badge>;
  };

  return (
    <div className="App" style={{ backgroundColor: '#f8f9fa', minHeight: '100vh', paddingTop: '50px', paddingBottom: '50px' }}>
      <Container>
        <div className="text-center mb-4">
          <h1 className="display-4 fw-bold text-primary">AI Resume Screener</h1>
          <p className="lead text-muted">Smart candidate matching powered by Machine Learning</p>
        </div>

        <Card className="shadow-lg" style={{ maxWidth: '800px', margin: '0 auto' }}>
          <Card.Body className="p-4">
            <Form onSubmit={handleSubmit}>
              <Form.Group className="mb-4">
                <Form.Label className="fw-bold">Job Description</Form.Label>
                <Form.Control
                  as="textarea"
                  rows={6}
                  placeholder="Enter the job description here..."
                  value={jobDescription}
                  onChange={(e) => setJobDescription(e.target.value)}
                  disabled={loading}
                />
              </Form.Group>

              <Form.Group className="mb-4">
                <Form.Label className="fw-bold">Upload Resume (PDF)</Form.Label>
                <Form.Control
                  type="file"
                  accept=".pdf"
                  onChange={handleFileChange}
                  disabled={loading}
                />
                {resumeFile && (
                  <Form.Text className="text-success">
                    ✓ Selected: {resumeFile.name}
                  </Form.Text>
                )}
              </Form.Group>

              {error && (
                <Alert variant="danger" dismissible onClose={() => setError(null)}>
                  {error}
                </Alert>
              )}

              <div className="d-grid gap-2">
                <Button
                  variant="primary"
                  size="lg"
                  type="submit"
                  disabled={loading}
                >
                  {loading ? (
                    <>
                      <Spinner
                        as="span"
                        animation="border"
                        size="sm"
                        role="status"
                        aria-hidden="true"
                        className="me-2"
                      />
                      Analyzing...
                    </>
                  ) : (
                    'Analyze Match'
                  )}
                </Button>
              </div>
            </Form>

            {result && (
              <Card className="mt-4 border-primary">
                <Card.Header className="bg-primary text-white text-center">
                  <h5 className="mb-0">Analysis Results</h5>
                </Card.Header>
                <Card.Body className="text-center">
                  <div className="mb-3">
                    <h1 className="display-1 fw-bold text-primary mb-0">
                      {result.match_percentage || `${(result.match_score * 100).toFixed(1)}%`}
                    </h1>
                    <p className="text-muted mb-3">Match Score</p>
                    {result.details?.status && (
                      <div className="mb-3">
                        {getStatusBadge(result.details.status)}
                      </div>
                    )}
                  </div>
                  
                  {result.details && (
                    <div className="mt-4 text-start">
                      <hr />
                      <h6 className="fw-bold mb-3">Details:</h6>
                      <ul className="list-unstyled">
                        {result.details.ai_similarity_score !== undefined && (
                          <li className="mb-2">
                            <strong>AI Similarity Score:</strong> {(result.details.ai_similarity_score * 100).toFixed(1)}%
                          </li>
                        )}
                        {result.details.resume_length !== undefined && (
                          <li className="mb-2">
                            <strong>Resume Length:</strong> {result.details.resume_length} characters
                          </li>
                        )}
                      </ul>
                    </div>
                  )}
                </Card.Body>
              </Card>
            )}
          </Card.Body>
        </Card>

        <div className="text-center mt-4">
          <p className="text-muted">© 2025 AI Resume Screener | Built with React & Flask</p>
        </div>
      </Container>
    </div>
  );
}

export default App;
