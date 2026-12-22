import { StyleSheet, View } from 'react-native';

import { Button } from './Button';
import { Text } from './Text';
import { space } from './theme';

type Props = {
  title: string;
  body: string;
  buttonLabel?: string;
  onPress?: () => void;
};

export function Message(props: Props) {
  return (
    <View style={styles.box} accessibilityLiveRegion="polite">
      <Text kind="title" style={styles.center}>
        {props.title}
      </Text>
      <Text muted style={styles.center}>
        {props.body}
      </Text>
      {props.buttonLabel !== undefined && props.onPress !== undefined && (
        <Button label={props.buttonLabel} onPress={props.onPress} />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  box: { padding: space.large, paddingTop: space.huge, gap: space.medium },
  center: { textAlign: 'center' },
});
