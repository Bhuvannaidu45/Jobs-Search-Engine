/**
 * Resume Upload Component
 * Drag & drop file upload with validation and visual feedback
 */

'use client';

import { useState } from 'react';
import styles from './ResumeUpload.module.css';

export default function ResumeUpload({ onUploadSuccess, onUploadError }) {
    const [isDragging, setIsDragging] = useState(false);
    const [isUploading, setIsUploading] = useState(false);

    const handleDragOver = (e) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        setIsDragging(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragging(false);

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    };

    const handleFileInput = (e) => {
        const files = e.target.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    };

    const handleFile = (file) => {
        // Validate file type
        const validTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
        const validExtensions = ['.pdf', '.docx'];
        const fileExtension = '.' + file.name.split('.').pop().toLowerCase();

        if (!validTypes.includes(file.type) && !validExtensions.includes(fileExtension)) {
            onUploadError('Invalid file type. Please upload a PDF or DOCX file.');
            return;
        }

        // Validate file size (10MB)
        const maxSize = 10 * 1024 * 1024;
        if (file.size > maxSize) {
            onUploadError('File too large. Maximum size is 10MB.');
            return;
        }

        // Upload file
        setIsUploading(true);
        onUploadSuccess(file);
    };

    return (
        <div className={styles.uploadContainer}>
            <div
                className={`${styles.dropZone} ${isDragging ? styles.dragging : ''} ${isUploading ? styles.uploading : ''}`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
            >
                <input
                    type="file"
                    id="resume-upload"
                    className={styles.fileInput}
                    accept=".pdf,.docx"
                    onChange={handleFileInput}
                    disabled={isUploading}
                />

                <label htmlFor="resume-upload" className={styles.uploadLabel}>
                    <div className={styles.uploadIcon}>
                        {isUploading ? (
                            <div className="spinner"></div>
                        ) : (
                            <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                                <polyline points="17 8 12 3 7 8" />
                                <line x1="12" y1="3" x2="12" y2="15" />
                            </svg>
                        )}
                    </div>

                    <h3 className={styles.uploadTitle}>
                        {isUploading ? 'Uploading...' : isDragging ? 'Drop your resume here' : 'Upload Your Resume'}
                    </h3>

                    <p className={styles.uploadDescription}>
                        {isUploading ? 'Processing your resume...' : 'Drag & drop or click to browse'}
                    </p>

                    <div className={styles.uploadHint}>
                        <span className="badge">PDF</span>
                        <span className="badge">DOCX</span>
                        <span className={styles.uploadSize}>Max 10MB</span>
                    </div>
                </label>
            </div>
        </div>
    );
}
