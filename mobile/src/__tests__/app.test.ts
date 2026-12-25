import AsyncStorage from '@react-native-async-storage/async-storage';

import { ApiError } from '@/data/apiClient';
import { eraseFirstPages, loadFirstPage, storeFirstPage } from '@/data/discoverCache';
import { loadLibrary, storeLibrary } from '@/data/libraryRepository';
import { parseRecommendations, parseShow } from '@/data/parse';
import { getRecommendations } from '@/data/showRepository';
import { addRecent, EMPTY_LIBRARY, hide, hiddenIds, isSaved, toggleSaved, unhide } from '@/domain/library';
import { genreColor } from '@/domain/genreColor';
import { commonGenres, shortGenreList, visibleResults, withGenre } from '@/domain/results';
import { decideSwipe } from '@/domain/swipe';
import { joinPages } from '@/state/useShowSearch';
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
  const request = getRecommendations({ kind: 'username', username: 'someone' }, [3], [4], true);
  await expect(request).rejects.toThrow('Private list');
  expect(fake.mock.calls[0][0]).not.toContain('someone');
  expect(JSON.parse(fake.mock.calls[0][1].body)).toEqual({
    username: 'someone',
    hiddenIds: [3],
    recentIds: [4],
    mature: true,
  });
});

test('being offline gives a clear message', async () => {
  globalThis.fetch = jest.fn().mockRejectedValue(new Error('x')) as unknown as typeof fetch;
  const request = getRecommendations({ kind: 'favorites', ids: [1, 2, 3] }, [], [], false);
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

test('recent suggestions are newest first, without repeats, and limited', () => {
  let library = addRecent(EMPTY_LIBRARY, [1, 2, 3]);
  library = addRecent(library, [3, 4]);
  expect(library.recentIds).toEqual([3, 4, 1, 2]);
  const many: number[] = [];
  for (let id = 1; id <= 150; id++) {
    many.push(id);
  }
  expect(addRecent(library, many).recentIds.length).toBe(100);
});

test('a library saved by an older version still loads', async () => {
  await AsyncStorage.setItem('library.v1', '{"agreed":true,"saved":[],"hidden":[]}');
  expect(await loadLibrary()).toEqual({ ...EMPTY_LIBRARY, agreed: true });
});

test('pages join without repeats', () => {
  const joined = joinPages([makeShow(1), makeShow(2)], [makeShow(2), makeShow(3)]);
  const ids: number[] = [];
  for (const show of joined) {
    ids.push(show.id);
  }
  expect(ids).toEqual([1, 2, 3]);
});

test('mature shows stay off unless storage holds a real true', async () => {
  for (const value of ['"true"', '1', 'null']) {
    await AsyncStorage.setItem('library.v1', '{"agreed":true,"mature":' + value + '}');
    expect((await loadLibrary()).mature).toBe(false);
  }
});

test('right always means yes and left always means no', () => {
  const width = 390;
  for (const milliseconds of [0, 1, 16, 80, 300, 2000]) {
    for (const length of [51, 120, 200, 380]) {
      expect(decideSwipe(length, milliseconds, width)).not.toBe('left');
      expect(decideSwipe(-length, milliseconds, width)).not.toBe('right');
    }
  }
  expect(decideSwipe(80, 60, width)).toBe('right');
  expect(decideSwipe(-80, 60, width)).toBe('left');
  expect(decideSwipe(150, 1500, width)).toBe('right');
  expect(decideSwipe(40, 10, width)).toBeNull();
  expect(decideSwipe(80, 900, width)).toBeNull();
  expect(decideSwipe(0, 0, width)).toBeNull();
});

test('the first page is remembered, and mature shows stay separate', async () => {
  await storeFirstPage(true, [makeShow(5)]);
  expect(await loadFirstPage(false)).toEqual([]);
  await storeFirstPage(false, [makeShow(6)]);
  expect((await loadFirstPage(false))[0].id).toBe(6);
  await eraseFirstPages();
  expect(await loadFirstPage(true)).toEqual([]);
  expect(await loadFirstPage(false)).toEqual([]);
});

test('an old or damaged first page is ignored', async () => {
  const tenDays = 10 * 24 * 60 * 60 * 1000;
  const old = { savedAt: Date.now() - tenDays, shows: [makeShow(7)] };
  await AsyncStorage.setItem('discover.v1', JSON.stringify(old));
  expect(await loadFirstPage(false)).toEqual([]);
  await AsyncStorage.setItem('discover.v1', '{broken');
  expect(await loadFirstPage(false)).toEqual([]);
});

test('the short genre list always includes the chosen genre', () => {
  const genres = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J'];
  expect(shortGenreList(genres, '')).toHaveLength(8);
  expect(shortGenreList(genres, 'J')).toContain('J');
  expect(shortGenreList(genres, 'A')).toHaveLength(8);
});
