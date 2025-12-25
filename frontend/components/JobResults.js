/**
 * Job Results Component
 * Displays grid of matched job cards
 */

'use client';

import JobCard from './JobCard';
import styles from './JobResults.module.css';

export default function JobResults({ jobs, onReset }) {
    return (
        <div className={styles.resultsContainer}>
            {/* Header */}
            <div className={styles.resultsHeader}>
                <div className={styles.headerContent}>
                    <h2 className={styles.resultsTitle}>
                        Your Matched Opportunities
                    </h2>
                    <p className={styles.resultsCount}>
                        Found <span className="text-gradient">{jobs.length}</span> highly relevant {jobs.length === 1 ? 'job' : 'jobs'} for you
                    </p>
                </div>

                <button onClick={onReset} className="btn btn-secondary">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8" />
                        <path d="M21 3v5h-5" />
                        <path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16" />
                        <path d="M3 21v-5h5" />
                    </svg>
                    Upload New Resume
                </button>
            </div>

            {/* Jobs Grid */}
            <div className={styles.jobsGrid}>
                {jobs.map((job, index) => (
                    <JobCard key={index} job={job} index={index} />
                ))}
            </div>

            {/* Footer */}
            <div className={styles.resultsFooter}>
                <p className={styles.footerText}>
                    💡 Tip: Click on any job card to expand the full description
                </p>
            </div>
        </div>
    );
}
