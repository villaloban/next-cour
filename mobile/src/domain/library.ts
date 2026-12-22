// Rules for saving and hiding shows. Each function returns a new library
// and leaves the old one alone, which makes them easy to test.

import { HiddenShow, Library, Show } from './types';

export const EMPTY_LIBRARY: Library = { agreed: false, saved: [], hidden: [] };
export const MAX_HIDDEN = 500;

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
  return { agreed: library.agreed, saved: saved, hidden: library.hidden };
}

export function toggleSaved(library: Library, show: Show): Library {
  const without = removeSaved(library, show.id);
  if (isSaved(library, show.id)) {
    return without;
  }
  return {
    agreed: library.agreed,
    saved: [show].concat(without.saved),
    hidden: library.hidden,
  };
}

export function unhide(library: Library, id: number): Library {
  const hidden: HiddenShow[] = [];
  for (const item of library.hidden) {
    if (item.id !== id) {
      hidden.push(item);
    }
  }
  return { agreed: library.agreed, saved: library.saved, hidden: hidden };
}

export function hide(library: Library, show: Show): Library {
  const cleaned = removeSaved(unhide(library, show.id), show.id);
  const hidden = [{ id: show.id, title: show.title }].concat(cleaned.hidden);
  return {
    agreed: library.agreed,
    saved: cleaned.saved,
    hidden: hidden.slice(0, MAX_HIDDEN),
  };
}

export function hiddenIds(library: Library): number[] {
  const ids: number[] = [];
  for (const item of library.hidden) {
    ids.push(item.id);
  }
  return ids;
}
