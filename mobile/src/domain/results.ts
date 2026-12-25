// Rules for choosing which results to show.

import { Recommendation } from './types';

const SHORT_LIST = 8;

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
  return genres;
}

// The genres to show before someone taps More. The chosen one always stays
// visible, so it's clear why the list is filtered.
export function shortGenreList(genres: string[], chosen: string): string[] {
  const short = genres.slice(0, SHORT_LIST);
  if (genres.includes(chosen) && !short.includes(chosen)) {
    short.push(chosen);
  }
  return short;
}
