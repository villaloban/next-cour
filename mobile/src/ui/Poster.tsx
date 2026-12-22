import { Image } from 'expo-image';
import { StyleSheet, View } from 'react-native';

import { Text } from './Text';
import { INK } from './theme';

type Props = {
  title: string;
  imageUrl: string | null;
  color: string;
  // The poster fills the space it is given. Set the size on the parent.
  titleSize?: number;
};

// Screen readers skip the picture, because the title is always given too.
export function Poster(props: Props) {
  const titleSize = props.titleSize || 14;
  return (
    <View
      accessibilityElementsHidden
      importantForAccessibility="no-hide-descendants"
      style={[styles.box, { backgroundColor: props.color }]}>
      {props.imageUrl === null && (
        <Text
          kind="title"
          color={INK}
          lines={5}
          style={[styles.title, { fontSize: titleSize, lineHeight: titleSize * 1.25 }]}>
          {props.title}
        </Text>
      )}
      {props.imageUrl !== null && (
        <Image
          source={{ uri: props.imageUrl }}
          style={StyleSheet.absoluteFill}
          contentFit="cover"
          transition={150}
          accessible={false}
        />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  box: { flex: 1, overflow: 'hidden', borderRadius: 6 },
  title: { padding: 8 },
});
