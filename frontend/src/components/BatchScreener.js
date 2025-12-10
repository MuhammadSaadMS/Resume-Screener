import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import axios from 'axios';
import { FiUpload, FiFileText } from 'react-icons/fi';
import './BatchScreener.css';

function BatchScreener({ setResults, loading, setLoading }) {
  const [resumeFiles, setResumeFiles] = useState([]);
  const [jobDescription, setJobDescription] = useState('');
  const [error, setError] = useState('');

  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      setResumeFiles(acceptedFiles);
      setError('');
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'text/plain': ['.txt']
    },
    multiple: true
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (resumeFiles.length === 0) {
      setError('Please upload at least one resume file');
      return;
    }

    if (!jobDescription.trim()) {
      setError('Please enter a job description');
      return;
    }

    setLoading(true);
    setError('');
    setResults(null);

    const formData = new FormData();
    resumeFiles.forEach(file => {
      formData.append('resume_files', file);
    });
    formData.append('job_description', jobDescription);

    try {
      const response = await axios.post('/api/batch-screen', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      setResults(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to screen resumes. Please try again.');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResumeFiles([]);
    setJobDescription('');
    setError('');
    setResults(null);
  };

  const removeFile = (index) => {
    setResumeFiles(files => files.filter((_, i) => i !== index));
  };

  return (
    <div className="batch-screener">
      <form onSubmit={handleSubmit}>
        {/* File Upload */}
        <div className="form-group">
          <label>Upload Multiple Resumes (PDF or TXT)</label>
          <div
            {...getRootProps()}
            className={`dropzone ${isDragActive ? 'active' : ''} ${resumeFiles.length > 0 ? 'has-file' : ''}`}
          >
            <input {...getInputProps()} />
            {resumeFiles.length > 0 ? (
              <div className="files-list">
                <FiFileText size={32} />
                <p>{resumeFiles.length} file{resumeFiles.length > 1 ? 's' : ''} selected</p>
                <small>Click to add more files</small>
              </div>
            ) : (
              <div className="upload-prompt">
                <FiUpload size={32} />
                <p>Drag & drop resumes here, or click to select</p>
                <small>You can upload multiple PDF and TXT files</small>
              </div>
            )}
          </div>

          {/* Selected Files List */}
          {resumeFiles.length > 0 && (
            <div className="selected-files">
              <h4>Selected Files:</h4>
              <ul>
                {resumeFiles.map((file, index) => (
                  <li key={index}>
                    <FiFileText />
                    <span>{file.name}</span>
                    <small>{(file.size / 1024).toFixed(2)} KB</small>
                    <button
                      type="button"
                      onClick={() => removeFile(index)}
                      className="remove-btn"
                    >
                      ×
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Job Description */}
        <div className="form-group">
          <label>Job Description</label>
          <textarea
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            placeholder="Enter the job description here...&#10;&#10;Example:&#10;Looking for a Senior Python Developer with 5+ years of experience in machine learning and data science. Must have strong skills in TensorFlow, PyTorch, and production ML deployment."
            rows="6"
            className="job-description-input"
          />
        </div>

        {/* Error Message */}
        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {/* Action Buttons */}
        <div className="button-group">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="spinner-small"></span>
                Processing {resumeFiles.length} resume{resumeFiles.length > 1 ? 's' : ''}...
              </>
            ) : (
              `Screen ${resumeFiles.length || ''} Resume${resumeFiles.length !== 1 ? 's' : ''}`
            )}
          </button>
          <button
            type="button"
            onClick={handleReset}
            className="btn btn-secondary"
            disabled={loading}
          >
            Reset
          </button>
        </div>
      </form>
    </div>
  );
}

export default BatchScreener;
