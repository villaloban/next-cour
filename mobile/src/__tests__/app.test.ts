import AsyncStorage from '@react-native-async-storage/async-storage';

import { ApiError } from '@/data/apiClient';
import { loadLibrary, storeLibrary } from '@/data/libraryRepository';
import { parseRecommendations, parseShow } from '@/data/parse';
import { getRecommendations } from '@/data/showRepository';
import { EMPTY_LIBRARY, hide, hiddenIds, isSaved, toggleSaved, unhide } from '@/domain/library';
import { genreColor } from '@/domain/genreColor';
import { commonGenres, visibleResults, withGenre } from '@/domain/results';
import { isValidUsername } from '@/domain/username';

jest.mock('@react-native-async-storage/async-storage', () =>
  require('@react-native-async-storage/async-storage/jest/async-storage-mock'),
);

function makeShow(id: number) {
  const show = parseShow({ id: id, title: 'Show ' + id });
  if (show === null) {
    throw new Error('bad test show');
  }
  return show;
}

test('saving, hiding and unhiding', () => {
  const show = makeShow(1);
  let library = toggleSaved(EMPTY_LIBRARY, show);
  expect(isSaved(library, 1)).toBe(true);
  library = hide(library, show);
  expect(isSaved(library, 1)).toBe(false);
  expect(hiddenIds(library)).toEqual([1]);
  library = unhide(library, 1);
  expect(hiddenIds(library)).toEqual([]);
  expect(EMPTY_LIBRARY.saved).toEqual([]);
});

test('hidden list never passes the server limit', () => {
  let library = EMPTY_LIBRARY;
  for (let id = 1; id <= 510; id++) {
    library = hide(library, makeShow(id));
  }
  expect(library.hidden.length).toBe(500);
});

test('usernames', () => {
  expect(isValidUsername('good_name-1')).toBe(true);
  for (const bad of ['', 'a', 'a b', '../x', 'x'.repeat(17), 'name\n']) {
    expect(isValidUsername(bad)).toBe(false);
  }
});

test('bad data from outside is dropped', () => {
  expect(parseShow(null)).toBeNull();
  expect(parseShow({ id: 'x', title: 'T' })).toBeNull();
  const evil = parseShow({ id: 1, title: 'T', imageUrl: 'https://cdn.myanimelist.net.evil.com/a' });
  expect(evil?.imageUrl).toBeNull();
  expect(parseRecommendations([{ show: { id: 1, title: 'T' } }, 5, null])).toEqual([]);
});

test('storage survives a round trip and damage', async () => {
  const library = toggleSaved(EMPTY_LIBRARY, makeShow(4));
  await storeLibrary(library);
  expect(await loadLibrary()).toEqual(library);
  await AsyncStorage.setItem('library.v1', '{broken');
  expect(await loadLibrary()).toEqual(EMPTY_LIBRARY);
});

test('usernames go in the body and server messages reach the person', async () => {
  const fake = jest.fn().mockResolvedValue({
    ok: false,
    json: async () => ({ error: { code: 'list_not_available', message: 'Private list' } }),
  });
  globalThis.fetch = fake as unknown as typeof fetch;
  const request = getRecommendations({ kind: 'username', username: 'someone' }, [3]);
  await expect(request).rejects.toThrow('Private list');
  expect(fake.mock.calls[0][0]).not.toContain('someone');
  expect(JSON.parse(fake.mock.calls[0][1].body)).toEqual({ username: 'someone', hiddenIds: [3] });
});

test('being offline gives a clear message', async () => {
  globalThis.fetch = jest.fn().mockRejectedValue(new Error('x')) as unknown as typeof fetch;
  const request = getRecommendations({ kind: 'favorites', ids: [1, 2, 3] }, []);
  await expect(request).rejects.toBeInstanceOf(ApiError);
});

test('filters and genre colors', () => {
  const reason = { showId: 9, showTitle: 'X', showImageUrl: null, sharedGenres: ['Drama'] };
  const first = { show: makeShow(1), reason: reason };
  const second = { show: makeShow(2), reason: reason };
  first.show.genres = ['Action', 'Sports'];
  second.show.genres = ['Action'];
  const results = [first, second];
  expect(visibleResults(results, [1])).toEqual([second]);
  expect(withGenre(results, 'Sports')).toEqual([first]);
  expect(commonGenres(results)[0]).toBe('Action');
  expect(genreColor(['Action', 'Sports'])).toBe(genreColor(['Sports']));
  expect(genreColor([])).not.toBe('');
});
