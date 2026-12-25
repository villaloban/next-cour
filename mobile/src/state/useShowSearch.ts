// Searches as the person types, but waits for a short pause first.
// Results arrive one page at a time, and loadMore gets the next page.

import { useEffect, useRef, useState } from 'react';

import { ApiError } from '@/data/apiClient';
import { loadFirstPage, storeFirstPage } from '@/data/discoverCache';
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
  // The person reached the end while the first page was still refreshing.
  const wantsMore = useRef(false);

  async function getNextPage(myNumber: number) {
    loadingMore.current = true;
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

  useEffect(() => {
    searchNumber.current = searchNumber.current + 1;
    const myNumber = searchNumber.current;
    loadingMore.current = false;
    wantsMore.current = false;
    const search = text.trim();
    const isFrontPage = search === '';

    function isOld(): boolean {
      return myNumber !== searchNumber.current;
    }

    async function run() {
      setLoading(true);
      setMoreFailed(false);
      let stored: Show[] = [];
      if (isFrontPage) {
        // Show last time's posters now, then swap in the fresh ones.
        stored = await loadFirstPage(mature);
        if (isOld()) {
          return;
        }
        if (stored.length > 0) {
          setShows(stored);
          setHasMore(true);
          setErrorMessage('');
        }
      }
      try {
        const page = await searchShows(search, 0, mature);
        if (isOld()) {
          return;
        }
        nextStart.current = page.shows.length;
        setShows(page.shows);
        setHasMore(page.hasMore);
        setErrorMessage('');
        if (isFrontPage && page.shows.length > 0) {
          storeFirstPage(mature, page.shows);
        }
        if (wantsMore.current && page.hasMore) {
          getNextPage(myNumber);
        }
      } catch (error) {
        if (isOld()) {
          return;
        }
        if (stored.length > 0) {
          // Keep the posters and offer "Load more", which tries again.
          nextStart.current = stored.length;
          setMoreFailed(true);
        } else {
          setShows([]);
          setHasMore(false);
          setErrorMessage(messageFor(error));
        }
      }
      setLoading(false);
    }

    // Only typing needs a pause. The front page should start at once.
    let pause = PAUSE_MS;
    if (isFrontPage) {
      pause = 0;
    }
    const timer = setTimeout(run, pause);
    return () => {
      clearTimeout(timer);
      // Anything still on its way belongs to the old search.
      searchNumber.current = searchNumber.current + 1;
    };
    // getNextPage uses the same text and mature as this effect.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [text, mature, attempt]);

  function loadMore() {
    if (loading) {
      wantsMore.current = true;
      return;
    }
    if (!hasMore || loadingMore.current) {
      return;
    }
    getNextPage(searchNumber.current);
  }

  function retry() {
    setAttempt(attempt + 1);
  }

  return { shows, loading, hasMore, moreFailed, errorMessage, loadMore, retry };
}
