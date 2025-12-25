/**
 * Job Card Component
 * Professional job card with collapsible description and match reasoning
 */

'use client';

import { useState } from 'react';
import styles from './JobCard.module.css';

export default function JobCard({ job, index }) {
    const [isExpanded, setIsExpanded] = useState(false);

    const getSourceBadgeColor = (source) => {
        if (source.includes('linkedin')) return styles.linkedin;
        if (source.includes('wellfound')) return styles.wellfound;
        if (source.includes('greenhouse')) return styles.greenhouse;
        if (source.includes('lever')) return styles.lever;
        return styles.default;
    };

    return (
        <div className={styles.jobCard} style={{ animationDelay: `${index * 0.1}s` }}>
            {/* Header */}
            <div className={styles.cardHeader}>
                <div className={styles.headerContent}>
                    <h3 className={styles.jobTitle}>{job.job_title}</h3>
                    <p className={styles.company}>{job.company}</p>

                    <div className={styles.metadata}>
                        <span className={styles.location}>
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" />
                                <circle cx="12" cy="10" r="3" />
                            </svg>
                            {job.location}
                        </span>
                        <span className={styles.jobType}>
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <rect x="2" y="7" width="20" height="14" rx="2" ry="2" />
                                <path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16" />
                            </svg>
                            {job.job_type}
                        </span>
                    </div>
                </div>

                <span className={`${styles.sourceBadge} ${getSourceBadgeColor(job.source)}`}>
                    {job.source.split('/')[2] || job.source}
                </span>
            </div>

            {/* Match Reasoning - Always Visible */}
            <div className={styles.matchSection}>
                <div className={styles.matchHeader}>
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
                        <polyline points="22 4 12 14.01 9 11.01" />
                    </svg>
                    <span className={styles.matchLabel}>Why this matches you</span>
                </div>
                <p className={styles.matchText}>{job.why_it_matches_my_profile}</p>
            </div>

            {/* Skills */}
            {job.required_skills && job.required_skills.length > 0 && (
                <div className={styles.skillsSection}>
                    <p className={styles.skillsLabel}>Required Skills:</p>
                    <div className={styles.skillsList}>
                        {job.required_skills.slice(0, 6).map((skill, idx) => (
                            <span key={idx} className="badge">{skill}</span>
                        ))}
                        {job.required_skills.length > 6 && (
                            <span className="badge">+{job.required_skills.length - 6} more</span>
                        )}
                    </div>
                </div>
            )}

            {/* Collapsible Description */}
            <div className={styles.descriptionSection}>
                <button
                    className={styles.expandButton}
                    onClick={() => setIsExpanded(!isExpanded)}
                >
                    <span>{isExpanded ? 'Hide' : 'View'} Job Description</span>
                    <svg
                        width="20"
                        height="20"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="2"
                        className={isExpanded ? styles.rotated : ''}
                    >
                        <polyline points="6 9 12 15 18 9" />
                    </svg>
                </button>

                {isExpanded && (
                    <div className={styles.descriptionContent}>
                        <p>{job.job_description}</p>
                    </div>
                )}
            </div>

            {/* Apply Button */}
            <a
                href={job.apply_link}
                target="_blank"
                rel="noopener noreferrer"
                className="btn btn-primary"
                style={{ width: '100%' }}
            >
                Apply Now
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="5" y1="12" x2="19" y2="12" />
                    <polyline points="12 5 19 12 12 19" />
                </svg>
            </a>
        </div>
    );
}
