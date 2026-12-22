import { router, Stack } from 'expo-router';
import { useState } from 'react';
import {
  ActivityIndicator,
  FlatList,
  LayoutChangeEvent,
  NativeScrollEvent,
  NativeSyntheticEvent,
  Pressable,
  ScrollView,
  StyleSheet,
  useWindowDimensions,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { genreColor } from '@/domain/genreColor';
import { hiddenIds, isSaved } from '@/domain/library';
import { commonGenres, visibleResults, withGenre } from '@/domain/results';
import { useLibrary } from '@/state/LibraryProvider';
import { useRecommendations } from '@/state/RecommendationsProvider';
import { Message } from '@/ui/Message';
import { PosterTile, TILE_GAP, tileWidth } from '@/ui/PosterTile';
import { Text } from '@/ui/Text';
import { TitleCard } from '@/ui/TitleCard';
import { INK, space, useTheme } from '@/ui/theme';

const COLUMNS = 3;

function openShow(id: number) {
  router.push({ pathname: '/show/[id]', params: { id: id } });
}

export default function Results() {
  const theme = useTheme();
  const screen = useWindowDimensions();
  const { library, toggleSaved, hide } = useLibrary();
  const { status, results, errorMessage, retry } = useRecommendations();
  const [showGrid, setShowGrid] = useState(false);
  const [genre, setGenre] = useState('');
  const [page, setPage] = useState(0);
  const [cardHeight, setCardHeight] = useState(0);

  if (status === 'loading') {
    return (
      <View style={styles.waiting} accessibilityLiveRegion="polite">
        <ActivityIndicator size="large" color={theme.primary} />
        <Text kind="title" style={styles.center}>
          Finding your next anime
        </Text>
        <Text muted style={styles.center}>
          This can take a minute if nobody has used the app recently.
        </Text>
      </View>
    );
  }
  if (status === 'failed') {
    return (
      <Message title="That didn't work" body={errorMessage} buttonLabel="Try again" onPress={retry} />
    );
  }

  const visible = visibleResults(results, hiddenIds(library));
  if (status === 'idle' || visible.length === 0) {
    return (
      <Message
        title="Nothing to show yet"
        body="Pick a few favorites and we'll find more like them."
        buttonLabel="Pick favorites"
        onPress={() => router.replace('/')}
      />
    );
  }

  // Hiding the last card would otherwise leave us past the end.
  const current = Math.min(page, visible.length - 1);
  let headerColor = theme.background;
  let headerInk = theme.text;
  let toggleLabel = 'Show cards';
  let position = '';
  if (!showGrid) {
    position = current + 1 + ' of ' + visible.length;
    headerColor = genreColor(visible[current].show.genres);
    headerInk = INK;
    toggleLabel = 'Show all';
  }

  function toggleView() {
    setPage(0);
    setShowGrid(!showGrid);
  }

  const header = (
    <Stack.Screen
      options={{
        title: position,
        headerStyle: { backgroundColor: headerColor },
        headerTintColor: headerInk,
        headerRight: () => (
          <Pressable accessibilityRole="button" onPress={toggleView} style={styles.toggle}>
            <Text color={headerInk} style={styles.toggleText}>
              {toggleLabel}
            </Text>
          </Pressable>
        ),
      }}
    />
  );

  if (!showGrid) {
    function measure(event: LayoutChangeEvent) {
      setCardHeight(event.nativeEvent.layout.height);
    }

    function updatePage(event: NativeSyntheticEvent<NativeScrollEvent>) {
      const next = Math.round(event.nativeEvent.contentOffset.x / screen.width);
      if (next !== page) {
        setPage(next);
      }
    }

    return (
      <SafeAreaView edges={['bottom']} style={{ flex: 1, backgroundColor: headerColor }}>
        {header}
        <View style={{ flex: 1 }} onLayout={measure}>
          {cardHeight > 0 && (
            <FlatList
              data={visible}
              extraData={library}
              horizontal
              pagingEnabled
              showsHorizontalScrollIndicator={false}
              onScroll={updatePage}
              scrollEventThrottle={32}
              initialNumToRender={2}
              windowSize={3}
              keyExtractor={(item) => String(item.show.id)}
              getItemLayout={(_, index) => ({
                length: screen.width,
                offset: screen.width * index,
                index: index,
              })}
              renderItem={(row) => (
                <TitleCard
                  item={row.item}
                  width={screen.width}
                  height={cardHeight}
                  saved={isSaved(library, row.item.show.id)}
                  onOpen={() => openShow(row.item.show.id)}
                  onSave={() => toggleSaved(row.item.show)}
                  onHide={() => hide(row.item.show)}
                />
              )}
            />
          )}
        </View>
      </SafeAreaView>
    );
  }

  function renderFilter(name: string) {
    let background = theme.card;
    let color = theme.text;
    if (name === genre) {
      background = theme.primary;
      color = theme.onPrimary;
    }
    return (
      <Pressable
        key={name}
        accessibilityRole="button"
        accessibilityState={{ selected: name === genre }}
        onPress={() => setGenre(name)}
        style={[styles.filter, { backgroundColor: background }]}>
        <Text kind="small" color={color} style={styles.toggleText}>
          {name || 'All'}
        </Text>
      </Pressable>
    );
  }

  return (
    <>
      {header}
      <FlatList
        data={withGenre(visible, genre)}
        numColumns={COLUMNS}
        keyExtractor={(item) => String(item.show.id)}
        columnWrapperStyle={{ gap: TILE_GAP }}
        contentContainerStyle={styles.grid}
        ListHeaderComponent={
          <View>
            <Text kind="display">Your next anime</Text>
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={styles.filters}>
              {[''].concat(commonGenres(visible)).map(renderFilter)}
            </ScrollView>
          </View>
        }
        ListEmptyComponent={<Message title="No matches" body="Choose another genre." />}
        ListFooterComponent={
          <Text kind="small" muted>
            Anime information and posters from MyAnimeList. Next Cour is not affiliated with
            MyAnimeList.
          </Text>
        }
        renderItem={(row) => (
          <PosterTile
            show={row.item.show}
            width={tileWidth(screen.width, COLUMNS, space.medium)}
            onPress={() => openShow(row.item.show.id)}
          />
        )}
      />
    </>
  );
}

const styles = StyleSheet.create({
  waiting: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    gap: space.medium,
    padding: space.large,
  },
  center: { textAlign: 'center' },
  toggle: { minHeight: 44, justifyContent: 'center', paddingHorizontal: 12 },
  toggleText: { fontWeight: '700' },
  grid: { padding: space.medium, paddingBottom: space.huge },
  filters: { gap: 8, paddingVertical: space.medium },
  filter: { minHeight: 44, borderRadius: 22, paddingHorizontal: 18, justifyContent: 'center' },
});
