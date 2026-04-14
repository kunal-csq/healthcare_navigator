/**
 * API client for Healthcare Navigator backend
 */
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export async function navigateQuery(query, options = {}) {
  const response = await fetch(`${API_BASE}/api/navigate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query,
      location: options.location || null,
      budget: options.budget || null,
      age: options.age || null,
    }),
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to process query');
  }

  return response.json();
}

export async function getSampleQueries() {
  const response = await fetch(`${API_BASE}/api/sample-queries`);
  if (!response.ok) throw new Error('Failed to fetch sample queries');
  return response.json();
}

export async function getHospitals() {
  const response = await fetch(`${API_BASE}/api/hospitals`);
  if (!response.ok) throw new Error('Failed to fetch hospitals');
  return response.json();
}
