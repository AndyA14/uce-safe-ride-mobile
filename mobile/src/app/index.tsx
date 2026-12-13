/** Pantalla de inicio ("/"). Provisional hasta tener el inicio de sesión. */
import { StyleSheet, Text, View } from 'react-native';

export default function HomeScreen() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>UCE Safe Ride</Text>
      <Text>Movilidad segura para la comunidad UCE</Text>
    </View>
  );
}

// Contenido centrado con el título destacado.
const styles = StyleSheet.create({
  container: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  title: { fontSize: 24, fontWeight: '700', marginBottom: 8 },
});
