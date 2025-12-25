/**
 * Loading States Component
 * Animated loading messages that build excitement during processing
 */

'use client';

import { useState, useEffect } from 'react';
import styles from './LoadingStates.module.css';

const loadingMessages = [
    { emoji: '🔍', text: 'Analyzing your resume...' },
    { emoji: '🧠', text: 'Understanding your experience & skills...' },
    { emoji: '🌍', text: 'Searching opportunities across the web...' },
    { emoji: '🎯', text: 'Matching roles based on your experience level...' },
    { emoji: '✨', text: 'Curating the best opportunities for you...' },
];

export default function LoadingStates() {
    const [currentIndex, setCurrentIndex] = useState(0);

    useEffect(() => {
        const interval = setInterval(() => {
            setCurrentIndex((prev) => (prev + 1) % loadingMessages.length);
        }, 2500);

        return () => clearInterval(interval);
    }, []);

    return (
        <div className={styles.loadingContainer}>
            <div className={styles.loadingContent}>
                {/* Animated Spinner */}
                <div className={styles.spinnerWrapper}>
                    <div className={styles.spinnerOuter}></div>
                    <div className={styles.spinnerInner}></div>
                    <div className={styles.spinnerCore}>
                        <span className={styles.emoji}>{loadingMessages[currentIndex].emoji}</span>
                    </div>
                </div>

                {/* Loading Messages */}
                <div className={styles.messageContainer}>
                    {loadingMessages.map((message, index) => (
                        <div
                            key={index}
                            className={`${styles.message} ${index === currentIndex ? styles.active : ''} ${index < currentIndex ? styles.completed : ''
                                }`}
                        >
                            <span className={styles.messageEmoji}>{message.emoji}</span>
                            <span className={styles.messageText}>{message.text}</span>
                            {index < currentIndex && (
                                <span className={styles.checkmark}>✓</span>
                            )}
                        </div>
                    ))}
                </div>

                {/* Progress Bar */}
                <div className={styles.progressBar}>
                    <div
                        className={styles.progressFill}
                        style={{ width: `${((currentIndex + 1) / loadingMessages.length) * 100}%` }}
                    ></div>
                </div>

                <p className={styles.loadingHint}>
                    This may take 10-20 seconds as we search for the best opportunities
                </p>
            </div>
        </div>
    );
}
