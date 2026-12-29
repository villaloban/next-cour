import { useRef, useState } from 'react';

import { ApiError } from '@/data/apiClient';
import { previewPreferences } from '@/data/preferenceRepository';
import { describePreferences, Preferences } from '@/domain/preferences';

export function usePreferencePreview() {
  const [applied, setApplied] = useState<Preferences>();
  const [open, setOpen] = useState(false);
  const [prompt, setPrompt] = useState('');
  const [draft, setDraft] = useState<Preferences>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const request = useRef(0);

  function close() {
    request.current++;
    setBusy(false);
    setOpen(false);
    setError('');
    setPrompt('');
    setDraft(undefined);
  }

  async function preview() {
    const id = ++request.current;
    setBusy(true);
    setError('');
    setDraft(undefined);
    try {
      const next = await previewPreferences(prompt);
      if (id !== request.current) return;
      if (describePreferences(next).length === 0) {
        setError('No filters found. Try a genre, episode count, rating or year.');
      } else {
        setDraft(next);
      }
    } catch (e) {
      if (id !== request.current) return;
      setError(e instanceof ApiError && e.code === 'too_many_requests'
        ? 'Please wait a minute before trying again.'
        : 'Preview unavailable. Cancel to continue with your current settings.');
    } finally {
      if (id === request.current) setBusy(false);
    }
  }

  function edit(value: string) {
    setPrompt(value);
    setDraft(undefined);
    setError('');
  }

  function apply() {
    if (draft) setApplied(draft);
    close();
  }

  return {
    applied, open, prompt, busy, error, draft, edit, apply, preview, close,
    show: () => setOpen(true),
    clear: () => setApplied(undefined),
  };
}
