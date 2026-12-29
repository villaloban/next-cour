import { postJson } from '@/data/apiClient';
import { previewPreferences } from '@/data/preferenceRepository';
import { getRecommendations } from '@/data/showRepository';
import { describePreferences } from '@/domain/preferences';
import { TasteSource } from '@/domain/types';

jest.mock('@/data/apiClient', () => ({ postJson: jest.fn() }));
const post = jest.mocked(postJson);
const empty = {
  requiredGenres: [], excludedGenres: [], preferredGenres: [],
  minEpisodes: null, maxEpisodes: null, minRating: null, minYear: null, maxYear: null,
};
beforeEach(() => post.mockReset());

test('preview sends only the prompt and drops unrecognized response keys', async () => {
  post.mockResolvedValue({ preferences: { ...empty, maxEpisodes: 24, other: true } });
  const draft = await previewPreferences('  under 25 episodes ');
  expect(post).toHaveBeenCalledWith('/api/v1/preferences/preview', { prompt: 'under 25 episodes' });
  expect(draft).toEqual({ ...empty, maxEpisodes: 24 });
  expect(describePreferences(draft)).toEqual(['Maximum episodes · 24']);
});

test('empty draft has no filters and a zero threshold remains visible', () => {
  expect(describePreferences(empty)).toEqual([]);
  expect(describePreferences({ ...empty, minRating: 0 })).toEqual(['Minimum rating · 0/10']);
});

test.each([{}, { ...empty, maxEpisodes: false }, { ...empty, requiredGenres: [4] }])(
  'malformed preview is rejected %#', async preferences => {
    post.mockResolvedValue({ preferences });
    await expect(previewPreferences('action')).rejects.toThrow();
  },
);

const sources: TasteSource[] = [{ kind: 'username', username: 'testuser' }, { kind: 'favorites', ids: [1, 2, 4] }];
test.each(sources)('confirmed filters reach $kind and can be cleared', async source => {
  const preferences = { ...empty, preferredGenres: ['action'] };
  post.mockResolvedValue({ recommendations: [] });
  await getRecommendations({ ...source, preferences }, [], [], false);
  expect(post.mock.calls[0][1]).toMatchObject({ preferences });
  await getRecommendations(source, [], [], false);
  expect(post.mock.calls[1][1]).not.toHaveProperty('preferences');
});
