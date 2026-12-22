// One recommendation, filling the screen like an anime title card.

import { Pressable, StyleSheet, View } from 'react-native';

import { Button } from './Button';
import { describe } from './describe';
import { Poster } from './Poster';
import { Text } from './Text';
import { INK, space } from './theme';
import { genreColor } from '@/domain/genreColor';
import { Recommendation } from '@/domain/types';

type Props = {
  item: Recommendation;
  width: number;
  height: number;
  saved: boolean;
  onOpen: () => void;
  onSave: () => void;
  onHide: () => void;
};

const POSTER_RATIO = 1.42;

export function TitleCard(props: Props) {
  const { show, reason } = props.item;
  const color = genreColor(show.genres);

  // The words take the space they need and the poster fills the rest, so
  // nothing overlaps on a small phone or with large text.
  const largestPoster = props.width * 0.76 * POSTER_RATIO;
  let titleSize = 38;
  if (props.height < 600) {
    titleSize = 28;
  }

  let saveLabel = 'Save';
  if (props.saved) {
    saveLabel = 'Saved ✓';
  }

  return (
    <View style={[styles.card, { width: props.width, height: props.height, backgroundColor: color }]}>
      <Pressable
        accessibilityRole="button"
        accessibilityLabel={show.title + '. Open details'}
        onPress={props.onOpen}
        style={styles.main}>
        <View style={styles.posterSpace}>
          <View style={[styles.poster, { maxHeight: largestPoster }]}>
            <Poster title={show.title} imageUrl={show.imageUrl} color="#FFFFFF" titleSize={26} />
          </View>
        </View>
        <View>
          <Text
            kind="display"
            color={INK}
            lines={3}
            shrink
            style={{ fontSize: titleSize, lineHeight: titleSize * 1.16 }}>
            {show.title}
          </Text>
          <Text kind="small" color={INK} style={styles.facts}>
            {describe(show)}
          </Text>
        </View>
      </Pressable>

      <View style={styles.reason}>
        <View style={styles.reasonPoster}>
          <Poster title={reason.showTitle} imageUrl={reason.showImageUrl} color="#FFFFFF" titleSize={8} />
        </View>
        <Text color={INK} lines={3} largest={1.4} style={styles.reasonText}>
          Because you liked {reason.showTitle}. Both have {joinWords(reason.sharedGenres)}.
        </Text>
      </View>

      <View style={styles.buttons}>
        <Button label={saveLabel} kind="onColor" wide onPress={props.onSave} />
        <Button label="Not for me" kind="quietOnColor" wide onPress={props.onHide} />
      </View>
    </View>
  );
}

export function joinWords(words: string[]): string {
  if (words.length < 2) {
    return words.join('');
  }
  const last = words[words.length - 1];
  return words.slice(0, words.length - 1).join(', ') + ' and ' + last;
}

const styles = StyleSheet.create({
  card: { padding: space.large, paddingTop: space.small, gap: space.medium },
  main: { flex: 1, gap: space.medium },
  posterSpace: { flex: 1, minHeight: 0, justifyContent: 'center', paddingVertical: 12 },
  poster: {
    height: '100%',
    aspectRatio: 1 / POSTER_RATIO,
    alignSelf: 'flex-end',
    marginRight: 12,
    transform: [{ rotate: '3deg' }],
  },
  facts: { marginTop: 4, fontWeight: '600' },
  reason: { flexDirection: 'row', gap: 12, alignItems: 'center' },
  reasonPoster: { width: 42, height: 60 },
  reasonText: { flex: 1 },
  buttons: { flexDirection: 'row', gap: 10 },
});
