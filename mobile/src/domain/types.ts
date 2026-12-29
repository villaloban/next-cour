import type { Preferences } from './preferences';

// The words the whole app uses. This folder knows nothing about screens,
// storage or the internet.

export type Show = {
  id: number;
  title: string;
  genres: string[];
  imageUrl: string | null;
  // A smaller picture that loads faster, for grids.
  thumbUrl: string | null;
  synopsis: string;
  mean: number | null;
  mediaType: string;
  year: string;
  episodes: number;
};

export type Reason = {
  showId: number;
  showTitle: string;
  showImageUrl: string | null;
  sharedGenres: string[];
};

export type Recommendation = {
  show: Show;
  reason: Reason;
};

export type HiddenShow = {
  id: number;
  title: string;
};

export type Library = {
  agreed: boolean;
  saved: Show[];
  hidden: HiddenShow[];
  // Shows we suggested lately, newest first, so new picks can be different.
  recentIds: number[];
  // Off unless an adult turns it on in Settings.
  mature: boolean;
};

export type TasteSource = (
  | { kind: 'username'; username: string }
  | { kind: 'favorites'; ids: number[] }
) & { preferences?: Preferences };
