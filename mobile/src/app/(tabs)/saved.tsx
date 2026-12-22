import { router } from 'expo-router';
import { FlatList, StyleSheet, useWindowDimensions } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { useLibrary } from '@/state/LibraryProvider';
import { Message } from '@/ui/Message';
import { PosterTile, TILE_GAP, tileWidth } from '@/ui/PosterTile';
import { Text } from '@/ui/Text';
import { space, useTheme } from '@/ui/theme';

const COLUMNS = 2;

export default function Saved() {
  const theme = useTheme();
  const screen = useWindowDimensions();
  const { library } = useLibrary();
  return (
    <SafeAreaView edges={['top']} style={{ flex: 1, backgroundColor: theme.background }}>
      <FlatList
        data={library.saved}
        numColumns={COLUMNS}
        keyExtractor={(show) => String(show.id)}
        columnWrapperStyle={{ gap: TILE_GAP }}
        contentContainerStyle={styles.list}
        ListHeaderComponent={
          <Text kind="display" style={styles.title}>
            Watch later
          </Text>
        }
        ListEmptyComponent={
          <Message
            title="Nothing saved yet"
            body="Save a recommendation and it will wait for you here."
            buttonLabel="Pick favorites"
            onPress={() => router.navigate('/')}
          />
        }
        renderItem={(row) => (
          <PosterTile
            show={row.item}
            width={tileWidth(screen.width, COLUMNS, space.medium)}
            onPress={() => router.push({ pathname: '/show/[id]', params: { id: row.item.id } })}
          />
        )}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  list: { padding: space.medium, paddingBottom: 100 },
  title: { marginBottom: space.large },
});
