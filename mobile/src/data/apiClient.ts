// The only file that uses the internet. It talks to our server and never to
// MyAnimeList directly, because the MyAnimeList key must stay on the server.

import { API_URL } from '@/config';

// Free servers fall asleep and can need close to a minute to wake up.
const TIMEOUT_MS = 75000;

export class ApiError extends Error {
  code: string;

  constructor(code: string, message: string) {
    super(message);
    this.code = code;
  }
}

function readServerError(body: unknown): ApiError {
  const outer = body as { error?: { code?: unknown; message?: unknown } } | null;
  if (outer && outer.error && typeof outer.error.message === 'string') {
    return new ApiError(String(outer.error.code), outer.error.message);
  }
  return new ApiError('server_error', 'Something went wrong. Please try again.');
}

async function send(path: string, options: RequestInit): Promise<Record<string, unknown>> {
  if (!__DEV__ && !API_URL.startsWith('https://')) {
    throw new ApiError('insecure', 'This build is missing a secure server address.');
  }

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    let response: Response;
    let body: unknown = null;
    try {
      response = await fetch(API_URL + path, {
        ...options,
        signal: controller.signal,
        credentials: 'omit',
      });
      body = await response.json();
    } catch {
      throw new ApiError(
        'offline',
        "We couldn't reach the server. Check your connection and try again.",
      );
    }
    if (!response.ok || typeof body !== 'object' || body === null) {
      throw readServerError(body);
    }
    return body as Record<string, unknown>;
  } finally {
    clearTimeout(timer);
  }
}

export function getJson(path: string): Promise<Record<string, unknown>> {
  return send(path, { method: 'GET' });
}

export function postJson(path: string, body: object): Promise<Record<string, unknown>> {
  return send(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}
