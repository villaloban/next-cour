import { Show } from '@/domain/types';

export function describe(show: Show): string {
  let text = show.year;
  if (show.episodes > 0) {
    if (text !== '') {
      text = text + ', ';
    }
    if (show.episodes === 1) {
      text = text + '1 episode';
    } else {
      text = text + show.episodes + ' episodes';
    }
  }
  return text;
}
