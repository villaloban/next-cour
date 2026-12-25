import { router } from 'expo-router';
import { useState } from 'react';
import {
  ActivityIndicator,
  FlatList,
  LayoutChangeEvent,
  Pressable,
  StyleSheet,
  useWindowDimensions,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { hiddenIds, isSaved } from '@/domain/library';
import { commonGenres, shortGenreList, visibleResults, withGenre } from '@/domain/results';
import { Direction } from '@/domain/swipe';
import { Recommendation } from '@/domain/types';
import { useLibrary } from '@/state/LibraryProvider';
import { useRecommendations } from '@/state/RecommendationsProvider';
import { Button } from '@/ui/Button';
import { Message } from '@/ui/Message';
import { PosterTile, TILE_GAP, tileWidth } from '@/ui/PosterTile';
import { SwipeCard } from '@/ui/SwipeCard';
import { Text } from '@/ui/Text';
import { TitleCard } from '@/ui/TitleCard';
import { TopBar } from '@/ui/TopBar';
import { space, useTheme } from '@/ui/theme';

const COLUMNS = 3;
const DECK_PADDING = 14;

function openShow(id: number) {
  router.push({ pathname: '/show/[id]', params: { id: id } });
}

export default function Results() {
  const theme = useTheme();
  const screen = useWindowDimensions();
  const { library } = useLibrary();
  const { status, results, errorMessage, swiped, again, keep, reject, undo } = useRecommendations();
  const [showGrid, setShowGrid] = useState(false);
  const [genre, setGenre] = useState('');
  const [allGenres, setAllGenres] = useState(false);
  const [cardHeight, setCardHeight] = useState(0);

  if (status === 'loading') {
    return (
      <View style={styles.screen}>
        <TopBar />
        <View style={styles.waiting} accessibilityLiveRegion="polite">
          <ActivityIndicator size="large" color={theme.primary} />
          <Text kind="title" style={styles.center}>
            Finding your next anime
          </Text>
          <Text muted style={styles.center}>
            This can take a minute if nobody has used the app recently.
          </Text>
        </View>
      </View>
    );
  }
  if (status === 'failed') {
    return (
      <View style={styles.screen}>
        <TopBar />
        <Message title="That didn't work" body={errorMessage} buttonLabel="Try again" onPress={again} />
      </View>
    );
  }
  if (status === 'idle' || results.length === 0) {
    return (
      <View style={styles.screen}>
        <TopBar />
        <Message
          title="Nothing to show yet"
          body="Pick a few favorites and we'll find more like them."
          buttonLabel="Pick favorites"
          onPress={() => router.replace('/')}
        />
      </View>
    );
  }

  const visible = visibleResults(results, hiddenIds(library));

  function wasSwiped(id: number): boolean {
    for (const swipe of swiped) {
      if (swipe.show.id === id) {
        return true;
      }
    }
    return false;
  }

  const deck: Recommendation[] = [];
  for (const item of visible) {
    if (!wasSwiped(item.show.id)) {
      deck.push(item);
    }
  }

  let title = '';
  let toggleLabel = 'Show cards';
  if (!showGrid) {
    toggleLabel = 'Show all';
    if (deck.length > 0) {
      title = deck.length + ' left';
    }
  }

  const topBar = (
    <TopBar title={title} actionLabel={toggleLabel} onAction={() => setShowGrid(!showGrid)} />
  );

  if (!showGrid) {
    function measure(event: LayoutChangeEvent) {
      setCardHeight(event.nativeEvent.layout.height);
    }

    function finishSwipe(item: Recommendation, direction: Direction) {
      if (direction === 'right') {
        keep(item.show);
      } else {
        reject(item.show);
      }
    }

    function renderCard(item: Recommendation, index: number) {
      return (
        <SwipeCard
          key={item.show.id}
          onTop={index === 0}
          onSwiped={(direction) => finishSwipe(item, direction)}>
          {(throwCard) => (
            <TitleCard
              item={item}
              width={screen.width - DECK_PADDING * 2}
              height={cardHeight}
              saved={isSaved(library, item.show.id)}
              onOpen={() => openShow(item.show.id)}
              onKeep={() => throwCard('right')}
              onReject={() => throwCard('left')}
            />
          )}
        </SwipeCard>
      );
    }

    let lastSwipe = "Swipe right to save, left if it's not for you";
    if (swiped.length > 0) {
      const last = swiped[swiped.length - 1];
      lastSwipe = 'Hid ' + last.show.title;
      if (last.kept) {
        lastSwipe = 'Saved ' + last.show.title;
      }
    }

    // Draw the next card first, so the top card is on top of it.
    const cards = [];
    if (deck.length > 1) {
      cards.push(renderCard(deck[1], 1));
    }
    if (deck.length > 0) {
      cards.push(renderCard(deck[0], 0));
    }

    return (
      <SafeAreaView edges={['bottom']} style={[styles.deckScreen, { backgroundColor: theme.background }]}>
        {topBar}
        <View style={styles.deck} onLayout={measure}>
          {cardHeight > 0 && cards}
          {deck.length === 0 && (
            <View style={styles.done}>
              <Text kind="display" style={styles.center}>
                That&apos;s this batch
              </Text>
              <Text muted style={styles.center}>
                The ones you kept are in Saved.
              </Text>
              <Button label="Get new picks" onPress={again} />
              <Button label="See saved" kind="quiet" onPress={() => router.navigate('/saved')} />
            </View>
          )}
        </View>
        <View style={styles.lastSwipe} accessibilityLiveRegion="polite">
          <Text kind="small" muted lines={1} style={styles.lastSwipeText}>
            {lastSwipe}
          </Text>
          {swiped.length > 0 && (
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Undo last swipe"
              onPress={undo}
              style={styles.headerButton}>
              <Text style={styles.strong}>Undo</Text>
            </Pressable>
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
        <Text kind="small" color={color} style={styles.strong}>
          {name || 'All'}
        </Text>
      </Pressable>
    );
  }

  const genres = commonGenres(visible);
  let filters = shortGenreList(genres, genre);
  const hasMoreGenres = genres.length > filters.length;
  let moreLabel = 'More';
  if (allGenres) {
    filters = genres;
    moreLabel = 'Less';
  }

  function getNewPicks() {
    // The new picks may not have the genre that was chosen for the old ones.
    setGenre('');
    setAllGenres(false);
    again();
  }

  return (
    <View style={styles.screen}>
      {topBar}
      <FlatList
        data={withGenre(visible, genre)}
        numColumns={COLUMNS}
        keyExtractor={(item) => String(item.show.id)}
        columnWrapperStyle={{ gap: TILE_GAP }}
        contentContainerStyle={styles.grid}
        ListHeaderComponent={
          <View>
            <Text kind="display">Your next anime</Text>
            <View style={styles.filters}>
              {renderFilter('')}
              {filters.map(renderFilter)}
              {(hasMoreGenres || allGenres) && (
                <Pressable
                  accessibilityRole="button"
                  accessibilityLabel={moreLabel + ' genres'}
                  onPress={() => setAllGenres(!allGenres)}
                  style={styles.headerButton}>
                  <Text kind="small" style={styles.moreGenres}>
                    {moreLabel}
                  </Text>
                </Pressable>
              )}
            </View>
          </View>
        }
        ListEmptyComponent={<Message title="No matches" body="Choose another genre." />}
        ListFooterComponent={
          <View style={styles.footer}>
            <Button label="Get new picks" onPress={getNewPicks} />
            <Text kind="small" muted>
              Anime information and posters from MyAnimeList. Next Cour is not affiliated with
              MyAnimeList.
            </Text>
          </View>
        }
        renderItem={(row) => (
          <PosterTile
            show={row.item.show}
            width={tileWidth(screen.width, COLUMNS, space.medium)}
            onPress={() => openShow(row.item.show.id)}
          />
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1 },
  waiting: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    gap: space.medium,
    padding: space.large,
  },
  center: { textAlign: 'center' },
  strong: { fontWeight: '700' },
  headerButton: { minHeight: 44, justifyContent: 'center', paddingHorizontal: 12 },
  deckScreen: { flex: 1, overflow: 'hidden' },
  deck: { flex: 1, margin: DECK_PADDING, marginTop: 6, marginBottom: 4 },
  done: { flex: 1, justifyContent: 'center', gap: space.medium, padding: space.large },
  lastSwipe: {
    minHeight: 48,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: space.medium,
  },
  lastSwipeText: { flexShrink: 1 },
  grid: { padding: space.medium, paddingBottom: space.huge },
  filters: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, paddingVertical: space.medium },
  moreGenres: { fontWeight: '700', textDecorationLine: 'underline' },
  filter: { minHeight: 44, borderRadius: 22, paddingHorizontal: 18, justifyContent: 'center' },
  footer: { gap: space.medium, marginTop: space.medium },
});
