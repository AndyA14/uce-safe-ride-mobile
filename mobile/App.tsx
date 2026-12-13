// Pantalla provisional mientras se arma la navegación de la app.
import { StatusBar } from 'expo-status-bar';
import { StyleSheet, Text, View } from 'react-native';

/** Componente raíz: muestra el nombre de la app centrado. */
export default function App() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>UCE Safe Ride</Text>
      <Text>Movilidad segura para la comunidad UCE</Text>
      <StatusBar style="auto" />
    </View>
  );
}

// Estilos de la pantalla: contenido centrado y título destacado.
const styles = StyleSheet.create({
  container: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  title: { fontSize: 24, fontWeight: '700', marginBottom: 8 },
});
