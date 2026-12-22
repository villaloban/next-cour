// Rules for choosing which results to show.

import { Recommendation } from './types';

const MAX_FILTERS = 10;

export function visibleResults(results: Recommendation[], hidden: number[]): Recommendation[] {
  const visible: Recommendation[] = [];
  for (const item of results) {
    if (!hidden.includes(item.show.id)) {
      visible.push(item);
    }
  }
  return visible;
}

export function withGenre(results: Recommendation[], genre: string): Recommendation[] {
  if (genre === '') {
    return results;
  }
  const matching: Recommendation[] = [];
  for (const item of results) {
    if (item.show.genres.includes(genre)) {
      matching.push(item);
    }
  }
  return matching;
}

export function commonGenres(results: Recommendation[]): string[] {
  const counts: Record<string, number> = {};
  for (const item of results) {
    for (const genre of item.show.genres) {
      counts[genre] = (counts[genre] || 0) + 1;
    }
  }
  const genres = Object.keys(counts);
  genres.sort((first, second) => counts[second] - counts[first]);
  return genres.slice(0, MAX_FILTERS);
}
