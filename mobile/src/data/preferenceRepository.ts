import { postJson } from './apiClient';
import { Preferences } from '@/domain/preferences';

function genres(value: unknown): string[] {
  if (!Array.isArray(value) || !value.every(g => typeof g === 'string' && g.trim())) {
    throw new Error('Invalid genre list');
  }
  return value;
}

function numberOrNull(value: unknown, integer = true): number | null {
  if (value === null) return null;
  if (typeof value !== 'number' || !Number.isFinite(value) || (integer && !Number.isInteger(value))) {
    throw new Error('Invalid preference value');
  }
  return value;
}

export async function previewPreferences(prompt: string): Promise<Preferences> {
  const body = await postJson('/api/v1/preferences/preview', { prompt: prompt.trim() });
  const data = body.preferences;
  if (!data || typeof data !== 'object') throw new Error('Missing preview');
  const p = data as Record<string, unknown>;
  // Send back only fields that the user can inspect.
  return {
    requiredGenres: genres(p.requiredGenres),
    excludedGenres: genres(p.excludedGenres),
    preferredGenres: genres(p.preferredGenres),
    minEpisodes: numberOrNull(p.minEpisodes),
    maxEpisodes: numberOrNull(p.maxEpisodes),
    minRating: numberOrNull(p.minRating, false),
    minYear: numberOrNull(p.minYear),
    maxYear: numberOrNull(p.maxYear),
  };
}
