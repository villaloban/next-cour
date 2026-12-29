// What the rest of the app calls when it needs shows.

import { ApiError, getJson, postJson } from './apiClient';
import { parseRecommendations, parseShows } from './parse';
import { Recommendation, Show, TasteSource } from '@/domain/types';

export type ShowPage = {
  shows: Show[];
  hasMore: boolean;
};

const TRIES = 8;
const PAUSE_MS = 3000;

function isWakingUp(error: unknown): boolean {
  if (error instanceof ApiError) {
    return error.code === 'starting' || error.code === 'source_unavailable';
  }
  return false;
}

// Right after the server wakes up it needs a moment to load its shows, so try
// a few more times before bothering the person.
async function getShowsJson(address: string): Promise<Record<string, unknown>> {
  for (let attempt = 1; attempt < TRIES; attempt = attempt + 1) {
    try {
      return await getJson(address);
    } catch (error) {
      if (!isWakingUp(error)) {
        throw error;
      }
    }
    await new Promise((resolve) => setTimeout(resolve, PAUSE_MS));
  }
  return getJson(address);
}

export async function searchShows(text: string, start: number, mature: boolean): Promise<ShowPage> {
  let address = '/api/v1/shows?q=' + encodeURIComponent(text) + '&start=' + start;
  if (mature) {
    address = address + '&mature=1';
  }
  const body = await getShowsJson(address);
  return { shows: parseShows(body.shows), hasMore: body.hasMore === true };
}

export async function getRecommendations(
  source: TasteSource,
  hiddenIds: number[],
  recentIds: number[],
  mature: boolean,
): Promise<Recommendation[]> {
  let request: object;
  if (source.kind === 'username') {
    request = { username: source.username, hiddenIds: hiddenIds, recentIds: recentIds, mature: mature };
  } else {
    request = { favoriteIds: source.ids, hiddenIds: hiddenIds, recentIds: recentIds, mature: mature };
  }
  if (source.preferences) {
    request = { ...request, preferences: source.preferences };
  }
  const body = await postJson('/api/v1/recommendations', request);
  return parseRecommendations(body.recommendations);
}
