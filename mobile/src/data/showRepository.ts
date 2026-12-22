// What the rest of the app calls when it needs shows.

import { getJson, postJson } from './apiClient';
import { parseRecommendations, parseShows } from './parse';
import { Recommendation, Show, TasteSource } from '@/domain/types';

export type ShowPage = {
  shows: Show[];
  hasMore: boolean;
};

export async function searchShows(text: string, start: number, mature: boolean): Promise<ShowPage> {
  let address = '/api/v1/shows?q=' + encodeURIComponent(text) + '&start=' + start;
  if (mature) {
    address = address + '&mature=1';
  }
  const body = await getJson(address);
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
  const body = await postJson('/api/v1/recommendations', request);
  return parseRecommendations(body.recommendations);
}
