// Runs a lookup and remembers its results until the app closes.
// The username and results are never written to the phone's storage.

import { createContext, ReactNode, useContext, useRef, useState } from 'react';

import { ApiError } from '@/data/apiClient';
import { getRecommendations } from '@/data/showRepository';
import { hiddenIds, isSaved } from '@/domain/library';
import { Recommendation, Show, TasteSource } from '@/domain/types';
import { useLibrary } from '@/state/LibraryProvider';

export type LookupStatus = 'idle' | 'loading' | 'done' | 'failed';

// Remembers how things were before a swipe, so Undo can put them back.
export type Swipe = {
  show: Show;
  kept: boolean;
  wasSaved: boolean;
};

type RecommendationsState = {
  status: LookupStatus;
  results: Recommendation[];
  errorMessage: string;
  // Shows already swiped, oldest first.
  swiped: Swipe[];
  start: (source: TasteSource) => void;
  // Runs the last lookup again, which also gives new picks.
  again: () => void;
  keep: (show: Show) => void;
  reject: (show: Show) => void;
  undo: () => void;
  clear: () => void;
};

const RecommendationsContext = createContext<RecommendationsState | null>(null);

export function RecommendationsProvider(props: { children: ReactNode }) {
  const { library, toggleSaved, hide, unhide, addRecent } = useLibrary();
  const [status, setStatus] = useState<LookupStatus>('idle');
  const [results, setResults] = useState<Recommendation[]>([]);
  const [errorMessage, setErrorMessage] = useState('');
  const [swiped, setSwiped] = useState<Swipe[]>([]);
  const lastSource = useRef<TasteSource | null>(null);
  // Each lookup gets a number. A slow answer to an old lookup is ignored.
  const lookupNumber = useRef(0);

  async function start(source: TasteSource) {
    lookupNumber.current = lookupNumber.current + 1;
    const myNumber = lookupNumber.current;
    lastSource.current = source;
    setStatus('loading');
    setResults([]);
    setSwiped([]);
    try {
      const found = await getRecommendations(
        source,
        hiddenIds(library),
        library.recentIds,
        library.mature,
      );
      if (myNumber === lookupNumber.current) {
        setResults(found);
        setStatus('done');
        const ids: number[] = [];
        for (const item of found) {
          ids.push(item.show.id);
        }
        addRecent(ids);
      }
    } catch (error) {
      if (myNumber === lookupNumber.current) {
        let message = 'Something went wrong. Please try again.';
        if (error instanceof ApiError) {
          message = error.message;
        }
        setErrorMessage(message);
        setStatus('failed');
      }
    }
  }

  function again() {
    if (lastSource.current !== null) {
      start(lastSource.current);
    }
  }

  function keep(show: Show) {
    const wasSaved = isSaved(library, show.id);
    if (!wasSaved) {
      toggleSaved(show);
    }
    setSwiped(swiped.concat([{ show: show, kept: true, wasSaved: wasSaved }]));
  }

  function reject(show: Show) {
    const wasSaved = isSaved(library, show.id);
    hide(show);
    setSwiped(swiped.concat([{ show: show, kept: false, wasSaved: wasSaved }]));
  }

  function undo() {
    if (swiped.length === 0) {
      return;
    }
    const last = swiped[swiped.length - 1];
    if (!last.kept) {
      unhide(last.show.id);
    }
    if (isSaved(library, last.show.id) !== last.wasSaved) {
      toggleSaved(last.show);
    }
    setSwiped(swiped.slice(0, swiped.length - 1));
  }

  function clear() {
    lookupNumber.current = lookupNumber.current + 1;
    lastSource.current = null;
    setResults([]);
    setSwiped([]);
    setStatus('idle');
  }

  const value: RecommendationsState = {
    status: status,
    results: results,
    errorMessage: errorMessage,
    start: start,
    swiped: swiped,
    again: again,
    keep: keep,
    reject: reject,
    undo: undo,
    clear: clear,
  };
  return (
    <RecommendationsContext.Provider value={value}>{props.children}</RecommendationsContext.Provider>
  );
}

export function useRecommendations(): RecommendationsState {
  const value = useContext(RecommendationsContext);
  if (value === null) {
    throw new Error('useRecommendations must be used inside RecommendationsProvider');
  }
  return value;
}
