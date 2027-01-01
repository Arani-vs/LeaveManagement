import { getAccessToken, logout } from './authService';

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '');

function extractApiError(payload, fallbackMessage) {
  if (!payload || typeof payload !== 'object') {
    return fallbackMessage;
  }
  if (typeof payload.detail === 'string' && payload.detail) {
    return payload.detail;
  }
  for (const value of Object.values(payload)) {
    if (Array.isArray(value) && value.length > 0 && typeof value[0] === 'string') {
      return value[0];
    }
    if (typeof value === 'string' && value) {
      return value;
    }
  }
  return fallbackMessage;
}

export async function getEmployeeDashboard(year) {
  const token = getAccessToken();
  if (!token) {
    const error = new Error('Your session has expired. Please sign in again.');
    error.status = 401;
    throw error;
  }

  const query = year ? `?year=${encodeURIComponent(year)}` : '';
  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/dashboard/employee/${query}`, {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  } catch {
    throw new Error('Unable to connect to the server. Please check your network or backend server.');
  }

  if (response.status === 401) {
    logout();
    const error = new Error('Your session has expired. Please sign in again.');
    error.status = 401;
    throw error;
  }

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    const error = new Error(extractApiError(data, 'Failed to load employee dashboard.'));
    error.status = response.status;
    throw error;
  }

  return data;
}
