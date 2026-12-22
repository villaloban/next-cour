// Decides what a finished swipe means. Right is yes, left is no.

export type Direction = 'left' | 'right';

const FAR_ENOUGH = 0.28;
const FAST_FLICK = 0.35;
// Even a fast flick has to go this far, so a nudge never counts.
const SHORTEST_FLICK = 50;

// distance: how far the finger moved. Right is above zero, left is below.
export function decideSwipe(
  distance: number,
  milliseconds: number,
  screenWidth: number,
): Direction | null {
  const length = Math.abs(distance);
  const speed = length / Math.max(milliseconds, 1);
  const longSwipe = length > screenWidth * FAR_ENOUGH;
  const quickFlick = length > SHORTEST_FLICK && speed > FAST_FLICK;
  if (!longSwipe && !quickFlick) {
    return null;
  }
  if (distance > 0) {
    return 'right';
  }
  return 'left';
}
