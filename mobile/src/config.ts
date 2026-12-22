// Public settings. Never put a secret here: it would ship inside the app.

const configuredUrl = process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8000';
export const API_URL = configuredUrl.replace(/\/+$/, '');
