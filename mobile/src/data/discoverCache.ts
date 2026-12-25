// Keeps the first Discover page on the phone, so the next launch can show
// posters right away while fresh ones load. It holds public show information
// only: nothing about the person.

import AsyncStorage from '@react-native-async-storage/async-storage';

import { parseShows } from './parse';
import { Show } from '@/domain/types';

const GENERAL_KEY = 'discover.v1';
// Kept apart, so mature shows can't appear once the setting is off.
const MATURE_KEY = 'discover.mature.v1';
const MAX_AGE_MS = 7 * 24 * 60 * 60 * 1000;

function keyFor(mature: boolean): string {
  if (mature) {
    return MATURE_KEY;
  }
  return GENERAL_KEY;
}

export async function loadFirstPage(mature: boolean): Promise<Show[]> {
  try {
    const text = await AsyncStorage.getItem(keyFor(mature));
    if (text === null) {
      return [];
    }
    const stored = JSON.parse(text);
    const age = Date.now() - Number(stored.savedAt);
    // "Not younger" also catches a missing or damaged date.
    if (!(age >= 0 && age < MAX_AGE_MS)) {
      return [];
    }
    return parseShows(stored.shows);
  } catch {
    return [];
  }
}

export async function storeFirstPage(mature: boolean, shows: Show[]): Promise<void> {
  try {
    await AsyncStorage.setItem(
      keyFor(mature),
      JSON.stringify({ savedAt: Date.now(), shows: shows }),
    );
  } catch {
    // This copy only saves time, so failing to write it is harmless.
  }
}

export async function eraseFirstPages(): Promise<void> {
  await AsyncStorage.removeItem(GENERAL_KEY);
  await AsyncStorage.removeItem(MATURE_KEY);
}
