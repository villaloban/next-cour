export type Preferences = {
  requiredGenres: string[];
  excludedGenres: string[];
  preferredGenres: string[];
  minEpisodes: number | null;
  maxEpisodes: number | null;
  minYear: number | null;
  maxYear: number | null;
  minRating: number | null;
};

export function describePreferences(p: Preferences): string[] {
  const rows: string[] = [];
  if (p.requiredGenres.length) rows.push('Must include ' + p.requiredGenres.join(', '));
  if (p.excludedGenres.length) rows.push('Exclude ' + p.excludedGenres.join(', '));
  if (p.preferredGenres.length) rows.push('Prefer ' + p.preferredGenres.join(', '));
  if (p.minEpisodes !== null) rows.push('Minimum episodes · ' + p.minEpisodes);
  if (p.maxEpisodes !== null) rows.push('Maximum episodes · ' + p.maxEpisodes);
  if (p.minRating !== null) rows.push('Minimum rating · ' + p.minRating + '/10');
  if (p.minYear !== null) rows.push('From ' + p.minYear);
  if (p.maxYear !== null) rows.push('Through ' + p.maxYear);
  return rows;
}
