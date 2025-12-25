/**
 * API client for backend communication
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Upload and parse a resume
 * @param {File} file - Resume file (PDF or DOCX)
 * @returns {Promise<Object>} - Upload response with session ID and parsed resume
 */
export async function uploadResume(file) {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE_URL}/api/upload-resume`, {
        method: 'POST',
        body: formData,
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to upload resume');
    }

    return response.json();
}

/**
 * Find matching jobs
 * @param {string} sessionId - Session ID from upload
 * @param {string[]} preferredRoles - Optional list of preferred job roles
 * @returns {Promise<Object>} Job search results
 */
export async function findJobs(sessionId, preferredRoles = []) {
    const response = await fetch(`${API_BASE_URL}/api/find-jobs`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            session_id: sessionId,
            preferred_roles: preferredRoles
        }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to find jobs');
    }

    return response.json();
}

/**
 * Check API health
 * @returns {Promise<Object>} - Health status
 */
export async function checkHealth() {
    const response = await fetch(`${API_BASE_URL}/api/health`);

    if (!response.ok) {
        throw new Error('API is not available');
    }

    return response.json();
}
