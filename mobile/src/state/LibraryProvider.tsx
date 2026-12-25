// Holds the one true copy of the library while the app is open.

import { Image } from 'expo-image';
import { createContext, ReactNode, useContext, useEffect, useRef, useState } from 'react';
import { Alert } from 'react-native';

import { eraseFirstPages } from '@/data/discoverCache';
import { eraseLibrary, loadLibrary, storeLibrary } from '@/data/libraryRepository';
import * as rules from '@/domain/library';
import { Library, Show } from '@/domain/types';

type LibraryState = {
  ready: boolean;
  library: Library;
  agree: () => void;
  toggleSaved: (show: Show) => void;
  hide: (show: Show) => void;
  unhide: (id: number) => void;
  addRecent: (ids: number[]) => void;
  setMature: (mature: boolean) => void;
  eraseAll: () => Promise<void>;
};

const LibraryContext = createContext<LibraryState | null>(null);

export function LibraryProvider(props: { children: ReactNode }) {
  const [ready, setReady] = useState(false);
  const [library, setLibrary] = useState<Library>(rules.EMPTY_LIBRARY);
  // Always the newest library, so two quick taps can't overwrite each other.
  const latest = useRef<Library>(rules.EMPTY_LIBRARY);
  // Writes wait in line, so an old one can't finish after a newer one.
  const writes = useRef<Promise<void>>(Promise.resolve());

  useEffect(() => {
    loadLibrary().then((loaded) => {
      latest.current = loaded;
      setLibrary(loaded);
      setReady(true);
    });
  }, []);

  function update(next: Library) {
    latest.current = next;
    setLibrary(next);
    writes.current = writes.current
      .then(() => storeLibrary(next))
      .catch(() => {
        Alert.alert("Couldn't save", 'Your phone may be out of storage space.');
      });
  }

  function agree() {
    update({ ...latest.current, agreed: true });
  }

  function toggleSaved(show: Show) {
    update(rules.toggleSaved(latest.current, show));
  }

  function hide(show: Show) {
    update(rules.hide(latest.current, show));
  }

  function unhide(id: number) {
    update(rules.unhide(latest.current, id));
  }

  function addRecent(ids: number[]) {
    update(rules.addRecent(latest.current, ids));
  }

  function setMature(mature: boolean) {
    update({ ...latest.current, mature: mature });
  }

  async function eraseAll() {
    try {
      await writes.current;
      await eraseLibrary();
      await eraseFirstPages();
    } catch {
      Alert.alert("Couldn't erase", 'Please try again, or delete the app to erase everything.');
      return;
    }
    // Cover images are cached on the phone too.
    await Promise.allSettled([Image.clearMemoryCache(), Image.clearDiskCache()]);
    latest.current = rules.EMPTY_LIBRARY;
    setLibrary(rules.EMPTY_LIBRARY);
  }

  const value: LibraryState = {
    ready: ready,
    library: library,
    agree: agree,
    toggleSaved: toggleSaved,
    hide: hide,
    unhide: unhide,
    addRecent: addRecent,
    setMature: setMature,
    eraseAll: eraseAll,
  };

  return <LibraryContext.Provider value={value}>{props.children}</LibraryContext.Provider>;
}

export function useLibrary(): LibraryState {
  const value = useContext(LibraryContext);
  if (value === null) {
    throw new Error('useLibrary must be used inside LibraryProvider');
  }
  return value;
}
