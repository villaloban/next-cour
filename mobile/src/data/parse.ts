// Checks data from outside (the server, or the phone's storage) before the
// app trusts it. Anything with the wrong shape is dropped, not shown.

import { HiddenShow, Library, Recommendation, Show } from '@/domain/types';

const IMAGE_HOSTS = ['cdn.myanimelist.net', 'api-cdn.myanimelist.net'];

type Fields = Record<string, unknown>;

function asFields(value: unknown): Fields | null {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) {
    return null;
  }
  return value as Fields;
}

function asList(value: unknown): unknown[] {
  if (Array.isArray(value)) {
    return value;
  }
  return [];
}

function asText(value: unknown): string {
  if (typeof value === 'string') {
    return value;
  }
  return '';
}

function asTextList(value: unknown): string[] {
  const result: string[] = [];
  for (const item of asList(value)) {
    if (typeof item === 'string') {
      result.push(item);
    }
  }
  return result;
}

function asId(value: unknown): number | null {
  if (typeof value === 'number' && Number.isInteger(value) && value > 0) {
    return value;
  }
  return null;
}

function asImageUrl(value: unknown): string | null {
  const text = asText(value);
  for (const host of IMAGE_HOSTS) {
    if (text.startsWith('https://' + host + '/')) {
      return text;
    }
  }
  return null;
}

export function parseShow(value: unknown): Show | null {
  const fields = asFields(value);
  if (fields === null) {
    return null;
  }
  const id = asId(fields.id);
  const title = asText(fields.title);
  if (id === null || title === '') {
    return null;
  }
  let mean: number | null = null;
  if (typeof fields.mean === 'number') {
    mean = fields.mean;
  }
  let episodes = 0;
  if (typeof fields.episodes === 'number') {
    episodes = fields.episodes;
  }
  return {
    id: id,
    title: title,
    genres: asTextList(fields.genres),
    imageUrl: asImageUrl(fields.imageUrl),
    thumbUrl: asImageUrl(fields.thumbUrl),
    synopsis: asText(fields.synopsis),
    mean: mean,
    mediaType: asText(fields.mediaType),
    year: asText(fields.year),
    episodes: episodes,
  };
}

export function parseShows(value: unknown): Show[] {
  const shows: Show[] = [];
  for (const item of asList(value)) {
    const show = parseShow(item);
    if (show !== null) {
      shows.push(show);
    }
  }
  return shows;
}

export function parseRecommendations(value: unknown): Recommendation[] {
  const results: Recommendation[] = [];
  for (const item of asList(value)) {
    const fields = asFields(item);
    if (fields === null) {
      continue;
    }
    const show = parseShow(fields.show);
    const reason = asFields(fields.reason);
    if (show === null || reason === null) {
      continue;
    }
    const showId = asId(reason.showId);
    if (showId === null) {
      continue;
    }
    results.push({
      show: show,
      reason: {
        showId: showId,
        showTitle: asText(reason.showTitle),
        showImageUrl: asImageUrl(reason.showImageUrl),
        sharedGenres: asTextList(reason.sharedGenres),
      },
    });
  }
  return results;
}

export function parseLibrary(value: unknown): Library {
  const fields = asFields(value);
  if (fields === null) {
    return { agreed: false, saved: [], hidden: [], recentIds: [], mature: false };
  }
  const hidden: HiddenShow[] = [];
  for (const item of asList(fields.hidden)) {
    const hiddenFields = asFields(item);
    if (hiddenFields === null) {
      continue;
    }
    const id = asId(hiddenFields.id);
    if (id !== null) {
      hidden.push({ id: id, title: asText(hiddenFields.title) });
    }
  }
  const recentIds: number[] = [];
  for (const item of asList(fields.recentIds)) {
    const id = asId(item);
    if (id !== null) {
      recentIds.push(id);
    }
  }
  return {
    agreed: fields.agreed === true,
    saved: parseShows(fields.saved),
    hidden: hidden,
    recentIds: recentIds,
    mature: fields.mature === true,
  };
}
