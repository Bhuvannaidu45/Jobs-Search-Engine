/**
 * Main Application Page
 * Orchestrates the entire job matching flow
 */

'use client';

import { useState } from 'react';
import ResumeUpload from '@/components/ResumeUpload';
import RoleSelection from '@/components/RoleSelection';
import LoadingStates from '@/components/LoadingStates';
import JobResults from '@/components/JobResults';
import { uploadResume, findJobs } from '@/lib/api';
import styles from './page.module.css';

export default function Home() {
    const [state, setState] = useState('upload'); // 'upload' | 'role_input' | 'loading' | 'results' | 'error'
    const [sessionId, setSessionId] = useState(null);
    const [jobs, setJobs] = useState([]);
    const [error, setError] = useState(null);
    const [candidateName, setCandidateName] = useState('');

    const handleUploadSuccess = async (file) => {
        try {
            setState('loading'); // Brief loading state while uploading
            setError(null);

            // Upload and parse resume
            const uploadResponse = await uploadResume(file);
            setSessionId(uploadResponse.session_id);
            setCandidateName(uploadResponse.parsed_resume.name);

            // Move to role selection instead of auto-finding jobs
            setState('role_input');
        } catch (err) {
            console.error('Error:', err);
            setError(err.message || 'An unexpected error occurred');
            setState('error');
        }
    };

    const handleRolesSubmit = async (preferredRoles) => {
        try {
            setState('loading');
            setError(null);

            // Find matching jobs with preferred roles
            const jobsResponse = await findJobs(sessionId, preferredRoles);
            setJobs(jobsResponse.jobs);

            setState('results');
        } catch (err) {
            console.error('Error:', err);
            setError(err.message || 'Failed to find jobs');
            setState('error');
        }
    };

    const handleUploadError = (errorMessage) => {
        setError(errorMessage);
        setState('error');

        // Auto-reset error after 5 seconds
        setTimeout(() => {
            if (state === 'error') {
                setState('upload');
                setError(null);
            }
        }, 5000);
    };

    const handleReset = () => {
        setState('upload');
        setSessionId(null);
        setJobs([]);
        setError(null);
        setCandidateName('');
    };

    return (
        <div className={styles.pageWrapper}>
            {/* Header */}
            <header className={styles.header}>
                <div className={styles.logo}>
                    <div className={styles.logoIcon}>
                        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                            <circle cx="12" cy="7" r="4" />
                        </svg>
                    </div>
                    <div className={styles.logoText}>
                        <h1 className={styles.logoTitle}>AI Job Matcher</h1>
                        <p className={styles.logoSubtitle}>Find your perfect opportunity</p>
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <main className={styles.mainContent}>
                {state === 'upload' && (
                    <div className={styles.uploadSection}>
                        <div className={styles.heroText}>
                            <h2 className={styles.heroTitle}>
                                Discover Jobs That Match Your Experience
                            </h2>
                            <p className={styles.heroDescription}>
                                Upload your resume and let our AI find the most relevant opportunities tailored to your skills and experience level.
                            </p>
                        </div>

                        <ResumeUpload
                            onUploadSuccess={handleUploadSuccess}
                            onUploadError={handleUploadError}
                        />

                        <div className={styles.features}>
                            <div className={styles.feature}>
                                <div className={styles.featureIcon}>🎯</div>
                                <h3 className={styles.featureTitle}>Smart Matching</h3>
                                <p className={styles.featureText}>AI-powered matching based on your experience level</p>
                            </div>
                            <div className={styles.feature}>
                                <div className={styles.featureIcon}>🌍</div>
                                <h3 className={styles.featureTitle}>Real-Time Search</h3>
                                <p className={styles.featureText}>Live job search across top platforms</p>
                            </div>
                            <div className={styles.feature}>
                                <div className={styles.featureIcon}>✨</div>
                                <h3 className={styles.featureTitle}>Curated Results</h3>
                                <p className={styles.featureText}>Only highly relevant opportunities</p>
                            </div>
                        </div>
                    </div>
                )}

                {state === 'role_input' && (
                    <div className={styles.uploadSection}>
                        <RoleSelection
                            onSubmit={handleRolesSubmit}
                            onBack={handleReset}
                        />
                    </div>
                )}

                {state === 'loading' && (
                    <div className={styles.loadingSection}>
                        <LoadingStates />
                    </div>
                )}

                {state === 'results' && (
                    <div className={styles.resultsSection}>
                        {candidateName && (
                            <div className={styles.welcomeMessage}>
                                <h2>Welcome, {candidateName}! 👋</h2>
                            </div>
                        )}
                        <JobResults jobs={jobs} onReset={handleReset} />
                    </div>
                )}

                {state === 'error' && (
                    <div className={styles.errorSection}>
                        <div className={styles.errorCard}>
                            <div className={styles.errorIcon}>
                                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                    <circle cx="12" cy="12" r="10" />
                                    <line x1="12" y1="8" x2="12" y2="12" />
                                    <line x1="12" y1="16" x2="12.01" y2="16" />
                                </svg>
                            </div>
                            <h3 className={styles.errorTitle}>Oops! Something went wrong</h3>
                            <p className={styles.errorMessage}>{error}</p>
                            <button onClick={handleReset} className="btn btn-primary">
                                Try Again
                            </button>
                        </div>
                    </div>
                )}
            </main>

            {/* Footer */}
            <footer className={styles.footer}>
                <p>Powered by AI • Built with ❤️</p>
            </footer>
        </div>
    );
}
