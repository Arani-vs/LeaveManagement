const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '');

const ACCESS_TOKEN_KEY = 'slms_access_token';
const REFRESH_TOKEN_KEY = 'slms_refresh_token';
const USER_KEY = 'slms_auth_user';

const ROLE_DASHBOARD_MAP = {
  EMPLOYEE: '/employee/dashboard',
  MANAGER: '/manager/dashboard',
  ADMIN: '/admin/dashboard',
};

export function getDashboardPathForRole(role) {
  return ROLE_DASHBOARD_MAP[role] || '/login';
}

export function getAccessToken() {
  return sessionStorage.getItem(ACCESS_TOKEN_KEY);
}

export function getRefreshToken() {
  return sessionStorage.getItem(REFRESH_TOKEN_KEY);
}

export function getStoredUser() {
  const raw = sessionStorage.getItem(USER_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function isAuthenticated() {
  return Boolean(getAccessToken() && getStoredUser()?.role);
}

export function logout() {
  sessionStorage.removeItem(ACCESS_TOKEN_KEY);
  sessionStorage.removeItem(REFRESH_TOKEN_KEY);
  sessionStorage.removeItem(USER_KEY);
}

function extractApiError(payload, fallbackMessage) {
  if (!payload || typeof payload !== 'object') {
    return fallbackMessage;
  }
  if (typeof payload.detail === 'string' && payload.detail) {
    return payload.detail;
  }
  if (Array.isArray(payload.non_field_errors) && payload.non_field_errors.length > 0) {
    return payload.non_field_errors[0];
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

export async function login(identifier, password) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/auth/login/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        identifier: identifier.trim(),
        password,
      }),
    });
  } catch {
    throw new Error('Unable to connect to the server. Please check your network or backend server.');
  }

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    throw new Error(extractApiError(data, 'Invalid email/username or password.'));
  }

  if (!data?.access || !data?.refresh || !data?.user?.role) {
    throw new Error('Unexpected authentication response from server.');
  }

  sessionStorage.setItem(ACCESS_TOKEN_KEY, data.access);
  sessionStorage.setItem(REFRESH_TOKEN_KEY, data.refresh);
  sessionStorage.setItem(USER_KEY, JSON.stringify(data.user));

  return data;
}

export async function getCurrentUser() {
  const token = getAccessToken();
  if (!token) {
    return null;
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/auth/me/`, {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  } catch {
    throw new Error('Unable to connect to the server.');
  }

  if (response.status === 401) {
    logout();
    return null;
  }

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    throw new Error(extractApiError(data, 'Failed to fetch current user profile.'));
  }

  sessionStorage.setItem(USER_KEY, JSON.stringify(data));
  return data;
}

export async function updateProfile({ full_name, email }) {
  const token = getAccessToken();
  if (!token) {
    const error = new Error('Your session has expired. Please sign in again.');
    error.status = 401;
    throw error;
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/auth/me/`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        full_name: full_name.trim(),
        email: email.trim(),
      }),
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
    const error = new Error(extractApiError(data, 'Failed to update profile.'));
    error.status = response.status;
    throw error;
  }

  sessionStorage.setItem(USER_KEY, JSON.stringify(data));
  return data;
}

export async function changePassword({
  current_password,
  new_password,
  confirm_password,
}) {
  const token = getAccessToken();
  if (!token) {
    const error = new Error('Your session has expired. Please sign in again.');
    error.status = 401;
    throw error;
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/auth/change-password/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        current_password,
        new_password,
        confirm_password,
      }),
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
    const error = new Error(extractApiError(data, 'Failed to change password.'));
    error.status = response.status;
    throw error;
  }

  return data;
}
