import { useState } from 'react';
import styles from './RoleSelection.module.css';

export default function RoleSelection({ onSubmit, onBack }) {
    const [roles, setRoles] = useState(['', '', '']);
    const [error, setError] = useState('');

    const handleRoleChange = (index, value) => {
        const newRoles = [...roles];
        newRoles[index] = value;
        setRoles(newRoles);
        if (error) setError('');
    };

    const handleSubmit = () => {
        const filledRoles = roles.filter(role => role.trim() !== '');

        if (filledRoles.length === 0) {
            setError('Please enter at least one job role');
            return;
        }

        onSubmit(filledRoles);
    };

    return (
        <div className={styles.container}>
            <div className={styles.card}>
                <div className={styles.header}>
                    <h2 className={styles.title}>What job roles are you looking for?</h2>
                    <p className={styles.subtitle}>
                        Enter up to 3 job titles to help us find the perfect match for you.
                    </p>
                </div>

                <div className={styles.form}>
                    {roles.map((role, index) => (
                        <div key={index} className={styles.inputGroup}>
                            <label className={styles.label}>
                                Preference {index + 1}
                            </label>
                            <input
                                type="text"
                                value={role}
                                onChange={(e) => handleRoleChange(index, e.target.value)}
                                placeholder={index === 0 ? "e.g. AI Engineer entry level" : "e.g. Machine Learning Engineer"}
                                className={styles.input}
                                autoFocus={index === 0}
                            />
                        </div>
                    ))}

                    {error && <div className={styles.error}>{error}</div>}

                    <div className={styles.actions}>
                        <button
                            type="button"
                            onClick={onBack}
                            className={styles.secondaryButton}
                        >
                            Back
                        </button>
                        <button
                            type="button"
                            onClick={handleSubmit}
                            className={styles.primaryButton}
                        >
                            Find Jobs
                            <span className={styles.arrow}>→</span>
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
