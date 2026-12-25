import { Pressable, StyleSheet, View } from 'react-native';

import { Poster } from './Poster';
import { Text } from './Text';
import { INK, useTheme } from './theme';
import { genreColor } from '@/domain/genreColor';
import { Show } from '@/domain/types';

type Props = {
  show: Show;
  width: number;
  selected?: boolean;
  onPress: () => void;
};

export const TILE_GAP = 10;

export function tileWidth(screenWidth: number, columns: number, padding: number): number {
  const gaps = TILE_GAP * (columns - 1);
  return Math.floor((screenWidth - padding * 2 - gaps) / columns);
}

export function PosterTile(props: Props) {
  const theme = useTheme();
  const color = genreColor(props.show.genres);
  // Shows saved by an older version only have the big picture.
  let picture = props.show.thumbUrl;
  if (picture === null) {
    picture = props.show.imageUrl;
  }
  let border = 'transparent';
  if (props.selected) {
    border = color;
  }
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={props.show.title}
      accessibilityState={{ selected: props.selected === true }}
      onPress={props.onPress}
      style={(state) => [{ width: props.width }, state.pressed && styles.pressed]}>
      <View style={[styles.frame, { height: props.width * 1.42, borderColor: border }]}>
        <Poster title={props.show.title} imageUrl={picture} color={color} />
        {props.selected && (
          <View style={[styles.check, { backgroundColor: color }]}>
            <Text color={INK} style={styles.checkMark}>
              ✓
            </Text>
          </View>
        )}
      </View>
      <Text kind="small" color={theme.text} lines={2} style={styles.name}>
        {props.show.title}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  frame: { borderWidth: 4, borderRadius: 10, margin: -4 },
  pressed: { opacity: 0.7 },
  check: {
    position: 'absolute',
    right: -4,
    bottom: -4,
    width: 36,
    height: 36,
    borderTopLeftRadius: 14,
    borderBottomRightRadius: 10,
    alignItems: 'center',
    justifyContent: 'center',
  },
  checkMark: { fontWeight: '900', fontSize: 18 },
  name: { marginTop: 10, marginBottom: 14, fontWeight: '600' },
});
