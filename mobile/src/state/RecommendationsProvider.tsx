// Runs a lookup and remembers its results until the app closes.
// The username and results are never written to the phone's storage.

import { createContext, ReactNode, useContext, useRef, useState } from 'react';

import { ApiError } from '@/data/apiClient';
import { getRecommendations } from '@/data/showRepository';
import { hiddenIds } from '@/domain/library';
import { Recommendation, TasteSource } from '@/domain/types';
import { useLibrary } from '@/state/LibraryProvider';

export type LookupStatus = 'idle' | 'loading' | 'done' | 'failed';

type RecommendationsState = {
  status: LookupStatus;
  results: Recommendation[];
  errorMessage: string;
  start: (source: TasteSource) => void;
  retry: () => void;
  clear: () => void;
};

const RecommendationsContext = createContext<RecommendationsState | null>(null);

export function RecommendationsProvider(props: { children: ReactNode }) {
  const { library } = useLibrary();
  const [status, setStatus] = useState<LookupStatus>('idle');
  const [results, setResults] = useState<Recommendation[]>([]);
  const [errorMessage, setErrorMessage] = useState('');
  const lastSource = useRef<TasteSource | null>(null);
  // Each lookup gets a number. A slow answer to an old lookup is ignored.
  const lookupNumber = useRef(0);

  async function start(source: TasteSource) {
    lookupNumber.current = lookupNumber.current + 1;
    const myNumber = lookupNumber.current;
    lastSource.current = source;
    setStatus('loading');
    setResults([]);
    try {
      const found = await getRecommendations(source, hiddenIds(library));
      if (myNumber === lookupNumber.current) {
        setResults(found);
        setStatus('done');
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

  function retry() {
    if (lastSource.current !== null) {
      start(lastSource.current);
    }
  }

  function clear() {
    lookupNumber.current = lookupNumber.current + 1;
    lastSource.current = null;
    setResults([]);
    setStatus('idle');
  }

  const value: RecommendationsState = {
    status: status,
    results: results,
    errorMessage: errorMessage,
    start: start,
    retry: retry,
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
