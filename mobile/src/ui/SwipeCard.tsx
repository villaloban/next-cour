// A card you can throw. Right keeps it, left rejects it.

// The refs and start position here are only used while handling a touch, never
// while drawing, but the linter can't tell.
/* eslint-disable react-hooks/refs, react-hooks/immutability, react-hooks/purity */

import { ReactNode, useEffect, useMemo, useRef, useState } from 'react';
import { AccessibilityInfo, Animated, PanResponder, StyleSheet, useWindowDimensions, View } from 'react-native';

import { Text } from './Text';
import { INK } from './theme';
import { decideSwipe, Direction } from '@/domain/swipe';

type Props = {
  onTop: boolean;
  onSwiped: (direction: Direction) => void;
  // The buttons on the card throw it too, so nobody has to swipe.
  children: (throwCard: (direction: Direction) => void) => ReactNode;
};

const START_DISTANCE = 8;
const THROW_MS = 220;

export function SwipeCard(props: Props) {
  const screen = useWindowDimensions();
  const [x] = useState(() => new Animated.Value(0));
  const [stack] = useState(() => new Animated.Value(props.onTop ? 1 : 0));
  const [reduceMotion, setReduceMotion] = useState(false);
  const thrown = useRef(false);
  const onSwiped = useRef(props.onSwiped);

  useEffect(() => {
    onSwiped.current = props.onSwiped;
  });

  useEffect(() => {
    AccessibilityInfo.isReduceMotionEnabled().then(setReduceMotion);
  }, []);

  // The card behind grows into place when it becomes the top card.
  useEffect(() => {
    if (props.onTop) {
      Animated.spring(stack, { toValue: 1, useNativeDriver: false }).start();
    }
  }, [props.onTop, stack]);

  const { throwCard, responder } = useMemo(() => {
    function throwIt(direction: Direction) {
      // Two quick taps must not count as two swipes.
      if (thrown.current) {
        return;
      }
      thrown.current = true;
      let target = screen.width * 1.4;
      if (direction === 'left') {
        target = -target;
      }
      let duration = THROW_MS;
      if (reduceMotion) {
        duration = 0;
      }
      Animated.timing(x, { toValue: target, duration: duration, useNativeDriver: false }).start(() =>
        onSwiped.current(direction),
      );
    }

    function putBack() {
      Animated.spring(x, { toValue: 0, friction: 6, useNativeDriver: false }).start();
    }

    // A swipe is judged only by where the finger landed and where it lifted.
    // The positions in between can arrive late, even during the next swipe,
    // which made a quick right swipe look like a left one.
    let startX = 0;
    let startY = 0;
    let startTime = 0;

    const pan = PanResponder.create({
      onStartShouldSetPanResponderCapture: (event) => {
        startX = event.nativeEvent.pageX;
        startY = event.nativeEvent.pageY;
        startTime = Date.now();
        // Not ours yet: this could still be a tap.
        return false;
      },
      // Taps and up-and-down movement are left for the buttons and the card.
      onMoveShouldSetPanResponderCapture: (event) => {
        const across = Math.abs(event.nativeEvent.pageX - startX);
        const down = Math.abs(event.nativeEvent.pageY - startY);
        return across > START_DISTANCE && across > down;
      },
      onPanResponderMove: (event) => {
        if (!thrown.current) {
          x.setValue(event.nativeEvent.pageX - startX);
        }
      },
      onPanResponderRelease: (event) => {
        const distance = event.nativeEvent.pageX - startX;
        const direction = decideSwipe(distance, Date.now() - startTime, screen.width);
        if (direction === null) {
          putBack();
        } else {
          throwIt(direction);
        }
      },
      onPanResponderTerminationRequest: () => false,
      onPanResponderTerminate: putBack,
    });
    return { throwCard: throwIt, responder: pan };
  }, [x, screen.width, reduceMotion]);

  let tilt = '10deg';
  if (reduceMotion) {
    tilt = '0deg';
  }
  const rotate = x.interpolate({
    inputRange: [-screen.width, 0, screen.width],
    outputRange: ['-' + tilt, '0deg', tilt],
  });
  const keepOpacity = x.interpolate({ inputRange: [20, 110], outputRange: [0, 1], extrapolate: 'clamp' });
  const rejectOpacity = x.interpolate({ inputRange: [-110, -20], outputRange: [1, 0], extrapolate: 'clamp' });
  const scale = stack.interpolate({ inputRange: [0, 1], outputRange: [0.94, 1] });

  let touches: 'auto' | 'none' = 'none';
  let readable: 'auto' | 'no-hide-descendants' = 'no-hide-descendants';
  if (props.onTop) {
    touches = 'auto';
    readable = 'auto';
  }

  return (
    <Animated.View
      {...responder.panHandlers}
      accessibilityElementsHidden={!props.onTop}
      importantForAccessibility={readable}
      style={[
        StyleSheet.absoluteFill,
        { pointerEvents: touches, transform: [{ translateX: x }, { rotate: rotate }, { scale: scale }] },
      ]}>
      {props.children(throwCard)}
      <View style={styles.stamps} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
        <Animated.View style={[styles.stamp, styles.keep, { opacity: keepOpacity }]}>
          <Text kind="title" color="#FFFFFF">
            Save
          </Text>
        </Animated.View>
        <Animated.View style={[styles.stamp, styles.reject, { opacity: rejectOpacity }]}>
          <Text kind="title" color={INK}>
            Not for me
          </Text>
        </Animated.View>
      </View>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  stamps: { ...StyleSheet.absoluteFill, pointerEvents: 'none' },
  stamp: { position: 'absolute', top: 36, borderRadius: 12, paddingHorizontal: 18, paddingVertical: 8 },
  keep: { left: 22, backgroundColor: INK, transform: [{ rotate: '-8deg' }] },
  reject: { right: 22, backgroundColor: '#FFFFFF', transform: [{ rotate: '8deg' }] },
});
