// Saves the person's library on their phone. Nothing here is uploaded.

import AsyncStorage from '@react-native-async-storage/async-storage';

import { parseLibrary } from './parse';
import { EMPTY_LIBRARY } from '@/domain/library';
import { Library } from '@/domain/types';

const KEY = 'library.v1';

export async function loadLibrary(): Promise<Library> {
  try {
    const text = await AsyncStorage.getItem(KEY);
    if (text === null) {
      return EMPTY_LIBRARY;
    }
    return parseLibrary(JSON.parse(text));
  } catch {
    // Damaged storage should mean an empty library, not a crash.
    return EMPTY_LIBRARY;
  }
}

export async function storeLibrary(library: Library): Promise<void> {
  await AsyncStorage.setItem(KEY, JSON.stringify(library));
}

export async function eraseLibrary(): Promise<void> {
  await AsyncStorage.removeItem(KEY);
}
