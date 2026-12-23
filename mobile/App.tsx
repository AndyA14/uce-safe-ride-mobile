import { StatusBar } from 'expo-status-bar';
import { StyleSheet, Text, View } from 'react-native';

import { brand } from '@shared/config/brand';

export default function App() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>{brand.appName}</Text>
      <Text>Movilidad segura para la comunidad UCE</Text>
      <StatusBar style="auto" />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  title: { fontSize: 24, fontWeight: '700', marginBottom: 8 },
});
