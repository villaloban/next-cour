// Searches as the person types, but waits for a short pause first.

import { useEffect, useState } from 'react';

import { ApiError } from '@/data/apiClient';
import { searchShows } from '@/data/showRepository';
import { Show } from '@/domain/types';

const PAUSE_MS = 350;

export function useShowSearch(text: string) {
  const [shows, setShows] = useState<Show[]>([]);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState('');
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function run() {
      setLoading(true);
      try {
        const found = await searchShows(text.trim());
        if (!cancelled) {
          setShows(found);
          setErrorMessage('');
        }
      } catch (error) {
        if (!cancelled) {
          let message = 'Something went wrong. Please try again.';
          if (error instanceof ApiError) {
            message = error.message;
          }
          setShows([]);
          setErrorMessage(message);
        }
      }
      if (!cancelled) {
        setLoading(false);
      }
    }

    const timer = setTimeout(run, PAUSE_MS);
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [text, attempt]);

  function retry() {
    setAttempt(attempt + 1);
  }

  return { shows, loading, errorMessage, retry };
}
