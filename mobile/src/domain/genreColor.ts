// Every show gets a color from its genre, so color tells you something.
// All of these are light enough for dark text to be easy to read.

const COLORS: Record<string, string> = {
  Sports: '#FF9F5A',
  Romance: '#FF8FC0',
  'Sci-Fi': '#5CC8FF',
  Horror: '#9AA8FF',
  Mystery: '#9AA8FF',
  Suspense: '#9AA8FF',
  Supernatural: '#9AA8FF',
  Gourmet: '#FFD23F',
  Fantasy: '#3DDBB4',
  'Slice of Life': '#A6E05A',
  Comedy: '#FFD23F',
  Drama: '#BFA4FF',
  Adventure: '#FF9F5A',
  Action: '#FF7A6B',
};

const OTHER = '#C5D0F0';

// The order above matters: "Sports" says more about a show than "Action",
// and most shows are tagged with several genres.
export function genreColor(genres: string[]): string {
  for (const genre of Object.keys(COLORS)) {
    if (genres.includes(genre)) {
      return COLORS[genre];
    }
  }
  return OTHER;
}
