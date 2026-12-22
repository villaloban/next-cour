// What the rest of the app calls when it needs shows.

import { getJson, postJson } from './apiClient';
import { parseRecommendations, parseShows } from './parse';
import { Recommendation, Show, TasteSource } from '@/domain/types';

export async function searchShows(text: string): Promise<Show[]> {
  const body = await getJson('/api/v1/shows?q=' + encodeURIComponent(text));
  return parseShows(body.shows);
}

export async function getRecommendations(
  source: TasteSource,
  hiddenIds: number[],
): Promise<Recommendation[]> {
  let request: object;
  if (source.kind === 'username') {
    request = { username: source.username, hiddenIds: hiddenIds };
  } else {
    request = { favoriteIds: source.ids, hiddenIds: hiddenIds };
  }
  const body = await postJson('/api/v1/recommendations', request);
  return parseRecommendations(body.recommendations);
}
