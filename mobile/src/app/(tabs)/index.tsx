import { router } from 'expo-router';
import { useState } from 'react';
import {
  ActivityIndicator,
  FlatList,
  Pressable,
  StyleSheet,
  useWindowDimensions,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { genreColor } from '@/domain/genreColor';
import { Show } from '@/domain/types';
import { useLibrary } from '@/state/LibraryProvider';
import { useRecommendations } from '@/state/RecommendationsProvider';
import { useShowSearch } from '@/state/useShowSearch';
import { usePreferencePreview } from '@/state/usePreferencePreview';
import { PreferencePreview } from '@/ui/PreferencePreview';
import { Button } from '@/ui/Button';
import { Field } from '@/ui/Field';
import { Message } from '@/ui/Message';
import { Poster } from '@/ui/Poster';
import { PosterTile, TILE_GAP, tileWidth } from '@/ui/PosterTile';
import { Text } from '@/ui/Text';
import { space, useTheme } from '@/ui/theme';

const MINIMUM = 3;
const MAXIMUM = 20;
const COLUMNS = 3;
const TRAY_POSTERS = 4;

function without(shows: Show[], id: number): Show[] {
  const kept: Show[] = [];
  for (const show of shows) {
    if (show.id !== id) {
      kept.push(show);
    }
  }
  return kept;
}

export default function Discover() {
  const theme = useTheme();
  const screen = useWindowDimensions();
  const { start, status } = useRecommendations();
  const { library } = useLibrary();
  const preview = usePreferencePreview();
  const [text, setText] = useState('');
  const [picked, setPicked] = useState<Show[]>([]);
  const { shows, loading, hasMore, moreFailed, errorMessage, loadMore, retry } =
    useShowSearch(text, library.mature);
  const width = tileWidth(screen.width, COLUMNS, space.medium);

  function isPicked(id: number): boolean {
    return without(picked, id).length < picked.length;
  }

  function toggle(show: Show) {
    if (isPicked(show.id)) {
      setPicked(without(picked, show.id));
    } else if (picked.length < MAXIMUM) {
      setPicked(picked.concat([show]));
    }
  }

  function finish() {
    const ids: number[] = [];
    for (const show of picked) {
      ids.push(show.id);
    }
    start({ kind: 'favorites', ids, preferences: preview.applied });
    router.push('/results');
  }

  function renderPicked(show: Show) {
    return (
      <Pressable
        key={show.id}
        accessibilityRole="button"
        accessibilityLabel={'Remove ' + show.title}
        onPress={() => toggle(show)}
        style={styles.trayPoster}>
        <Poster title={show.title} imageUrl={show.thumbUrl} color={genreColor(show.genres)} titleSize={8} />
      </Pressable>
    );
  }

  let label = 'Find my next anime';
  if (picked.length < MINIMUM) {
    label = 'Pick ' + (MINIMUM - picked.length) + ' more';
  }

  let empty = <Message title="No matches" body="Try a shorter part of the title." />;
  if (loading) {
    empty = (
      <View style={styles.waiting}>
        <ActivityIndicator color={theme.primary} />
        <Text muted>Loading shows…</Text>
      </View>
    );
  } else if (errorMessage !== '') {
    empty = (
      <Message title="Couldn't load shows" body={errorMessage} buttonLabel="Try again" onPress={retry} />
    );
  }

  let footer = undefined;
  if (moreFailed) {
    footer = <Button label="Load more" kind="quiet" onPress={loadMore} />;
  } else if (hasMore) {
    footer = <ActivityIndicator color={theme.primary} style={styles.more} />;
  }

  return (
    <SafeAreaView edges={['top']} style={{ flex: 1, backgroundColor: theme.background }}>
      <FlatList
        data={shows}
        extraData={picked}
        numColumns={COLUMNS}
        keyExtractor={(show) => String(show.id)}
        columnWrapperStyle={{ gap: TILE_GAP }}
        contentContainerStyle={styles.list}
        keyboardShouldPersistTaps="handled"
        keyboardDismissMode="on-drag"
        ListHeaderComponent={
          <View style={styles.header}>
            <Text kind="display">Pick 3 you love</Text>
            <Field
              accessibilityLabel="Search anime"
              placeholder="Search anime"
              value={text}
              onChangeText={setText}
              autoCorrect={false}
              maxLength={60}
            />
            <PreferencePreview {...preview} />
            <View style={styles.links}>
              <Pressable accessibilityRole="button" onPress={() => router.push('/my-list')} style={styles.link}>
                <Text style={styles.linkText}>Use my MyAnimeList scores</Text>
              </Pressable>
              {status === 'done' && (
                <Pressable accessibilityRole="button" onPress={() => router.push('/results')} style={styles.link}>
                  <Text style={styles.linkText}>Last results</Text>
                </Pressable>
              )}
            </View>
          </View>
        }
        ListEmptyComponent={empty}
        ListFooterComponent={footer}
        // Ask for the next page about one and a half screens early.
        onEndReached={loadMore}
        onEndReachedThreshold={1.5}
        renderItem={(row) => (
          <PosterTile
            show={row.item}
            width={width}
            selected={isPicked(row.item.id)}
            onPress={() => toggle(row.item)}
          />
        )}
      />
      {picked.length > 0 && (
        <View style={[styles.tray, { backgroundColor: theme.background, borderColor: theme.border }]}>
          <View style={styles.trayPosters}>{picked.slice(-TRAY_POSTERS).map(renderPicked)}</View>
          <Button label={label} wide onPress={finish} disabled={picked.length < MINIMUM} />
        </View>
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  list: { paddingHorizontal: space.medium, paddingBottom: space.huge },
  header: { gap: 14, paddingTop: space.medium, paddingBottom: space.medium },
  links: { flexDirection: 'row', flexWrap: 'wrap', columnGap: space.large },
  link: { minHeight: 44, justifyContent: 'center' },
  linkText: { fontWeight: '600', textDecorationLine: 'underline' },
  more: { paddingVertical: space.large },
  waiting: { padding: space.huge, gap: space.medium, alignItems: 'center' },
  tray: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    paddingHorizontal: space.medium,
    paddingVertical: 10,
    borderTopWidth: 1,
  },
  trayPosters: { flexDirection: 'row', gap: 4 },
  trayPoster: { width: 38, height: 54 },
});
