import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import axios from 'axios';
import { FiUpload, FiFileText } from 'react-icons/fi';
import './ResumeUploader.css';

function ResumeUploader({ setResults, loading, setLoading }) {
  const [resumeFile, setResumeFile] = useState(null);
  const [jobDescription, setJobDescription] = useState('');
  const [error, setError] = useState('');

  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      setResumeFile(acceptedFiles[0]);
      setError('');
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'text/plain': ['.txt']
    },
    maxFiles: 1
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!resumeFile) {
      setError('Please upload a resume file');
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
    formData.append('resume_file', resumeFile);
    formData.append('job_description', jobDescription);

    try {
      const response = await axios.post('/api/screen-resume', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      setResults(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to screen resume. Please try again.');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResumeFile(null);
    setJobDescription('');
    setError('');
    setResults(null);
  };

  return (
    <div className="resume-uploader">
      <form onSubmit={handleSubmit}>
        {/* File Upload */}
        <div className="form-group">
          <label>Upload Resume (PDF or TXT)</label>
          <div
            {...getRootProps()}
            className={`dropzone ${isDragActive ? 'active' : ''} ${resumeFile ? 'has-file' : ''}`}
          >
            <input {...getInputProps()} />
            {resumeFile ? (
              <div className="file-info">
                <FiFileText size={32} />
                <p>{resumeFile.name}</p>
                <small>{(resumeFile.size / 1024).toFixed(2)} KB</small>
              </div>
            ) : (
              <div className="upload-prompt">
                <FiUpload size={32} />
                <p>Drag & drop resume here, or click to select</p>
                <small>Supports PDF and TXT files</small>
              </div>
            )}
          </div>
        </div>

        {/* Job Description */}
        <div className="form-group">
          <label>Job Description</label>
          <textarea
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            placeholder="Enter the job description here...&#10;&#10;Example:&#10;Looking for a Senior Python Developer with 5+ years of experience in machine learning and data science. Must have strong skills in TensorFlow, PyTorch, and production ML deployment."
            rows="8"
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
                Processing...
              </>
            ) : (
              'Screen Resume'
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

export default ResumeUploader;
