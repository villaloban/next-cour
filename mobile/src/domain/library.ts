// Rules for saving and hiding shows. Each function returns a new library
// and leaves the old one alone, which makes them easy to test.

import { HiddenShow, Library, Show } from './types';

export const EMPTY_LIBRARY: Library = {
  agreed: false,
  saved: [],
  hidden: [],
  recentIds: [],
  mature: false,
};
export const MAX_HIDDEN = 500;
// About five rounds of picks. After that, old suggestions can come back.
export const MAX_RECENT = 100;

export function isSaved(library: Library, id: number): boolean {
  for (const show of library.saved) {
    if (show.id === id) {
      return true;
    }
  }
  return false;
}

export function removeSaved(library: Library, id: number): Library {
  const saved: Show[] = [];
  for (const show of library.saved) {
    if (show.id !== id) {
      saved.push(show);
    }
  }
  return { ...library, saved: saved };
}

export function toggleSaved(library: Library, show: Show): Library {
  const without = removeSaved(library, show.id);
  if (isSaved(library, show.id)) {
    return without;
  }
  return { ...library, saved: [show].concat(without.saved) };
}

export function unhide(library: Library, id: number): Library {
  const hidden: HiddenShow[] = [];
  for (const item of library.hidden) {
    if (item.id !== id) {
      hidden.push(item);
    }
  }
  return { ...library, hidden: hidden };
}

export function hide(library: Library, show: Show): Library {
  const cleaned = removeSaved(unhide(library, show.id), show.id);
  const hidden = [{ id: show.id, title: show.title }].concat(cleaned.hidden);
  return { ...cleaned, hidden: hidden.slice(0, MAX_HIDDEN) };
}

export function hiddenIds(library: Library): number[] {
  const ids: number[] = [];
  for (const item of library.hidden) {
    ids.push(item.id);
  }
  return ids;
}

export function addRecent(library: Library, ids: number[]): Library {
  const recentIds = ids.slice();
  for (const id of library.recentIds) {
    if (!recentIds.includes(id)) {
      recentIds.push(id);
    }
  }
  return { ...library, recentIds: recentIds.slice(0, MAX_RECENT) };
}
