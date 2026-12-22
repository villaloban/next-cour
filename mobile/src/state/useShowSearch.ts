// Searches as the person types, but waits for a short pause first.
// Results arrive one page at a time, and loadMore gets the next page.

import { useEffect, useRef, useState } from 'react';

import { ApiError } from '@/data/apiClient';
import { searchShows } from '@/data/showRepository';
import { Show } from '@/domain/types';

const PAUSE_MS = 350;

// The server's list can change between pages, so skip shows we already have.
export function joinPages(current: Show[], next: Show[]): Show[] {
  const known = new Set<number>();
  for (const show of current) {
    known.add(show.id);
  }
  const joined = current.slice();
  for (const show of next) {
    if (!known.has(show.id)) {
      joined.push(show);
    }
  }
  return joined;
}

function messageFor(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  return 'Something went wrong. Please try again.';
}

export function useShowSearch(text: string, mature: boolean) {
  const [shows, setShows] = useState<Show[]>([]);
  const [loading, setLoading] = useState(true);
  const [hasMore, setHasMore] = useState(false);
  const [moreFailed, setMoreFailed] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [attempt, setAttempt] = useState(0);
  // Each new search gets a number, so a late page from an old one is ignored.
  const searchNumber = useRef(0);
  const nextStart = useRef(0);
  const loadingMore = useRef(false);

  useEffect(() => {
    searchNumber.current = searchNumber.current + 1;
    const myNumber = searchNumber.current;
    loadingMore.current = false;

    async function run() {
      setLoading(true);
      setMoreFailed(false);
      try {
        const page = await searchShows(text.trim(), 0, mature);
        if (myNumber !== searchNumber.current) {
          return;
        }
        nextStart.current = page.shows.length;
        setShows(page.shows);
        setHasMore(page.hasMore);
        setErrorMessage('');
      } catch (error) {
        if (myNumber !== searchNumber.current) {
          return;
        }
        setShows([]);
        setHasMore(false);
        setErrorMessage(messageFor(error));
      }
      setLoading(false);
    }

    const timer = setTimeout(run, PAUSE_MS);
    return () => {
      clearTimeout(timer);
      // Anything still on its way belongs to the old search.
      searchNumber.current = searchNumber.current + 1;
    };
  }, [text, mature, attempt]);

  async function loadMore() {
    if (loading || !hasMore || loadingMore.current) {
      return;
    }
    loadingMore.current = true;
    const myNumber = searchNumber.current;
    setMoreFailed(false);
    try {
      const page = await searchShows(text.trim(), nextStart.current, mature);
      if (myNumber !== searchNumber.current) {
        return;
      }
      nextStart.current = nextStart.current + page.shows.length;
      setShows((current) => joinPages(current, page.shows));
      setHasMore(page.hasMore && page.shows.length > 0);
    } catch {
      if (myNumber !== searchNumber.current) {
        return;
      }
      setMoreFailed(true);
    }
    loadingMore.current = false;
  }

  function retry() {
    setAttempt(attempt + 1);
  }

  return { shows, loading, hasMore, moreFailed, errorMessage, loadMore, retry };
}
