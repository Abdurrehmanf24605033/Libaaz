import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { getToken, clearToken } from '../api';
import { colors, spacing, fontSize } from '../theme';

export default function AccountScreen() {
  const navigation = useNavigation();
  const isLoggedIn = !!getToken();

  const handleLogout = () => {
    clearToken();
    navigation.replace('Login');
  };

  if (!isLoggedIn) {
    return (
      <View style={styles.centered}>
        <Text style={styles.muted}>Sign in to view your account.</Text>
        <TouchableOpacity style={styles.btn} onPress={() => navigation.navigate('Login')}>
          <Text style={styles.btnText}>Sign in</Text>
        </TouchableOpacity>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Account</Text>
      <TouchableOpacity style={styles.menuItem} onPress={() => navigation.navigate('Orders')}>
        <Text style={styles.menuText}>My Orders</Text>
      </TouchableOpacity>
      <TouchableOpacity style={[styles.menuItem, styles.logout]} onPress={handleLogout}>
        <Text style={styles.logoutText}>Sign out</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background, padding: spacing.lg },
  centered: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: spacing.lg },
  muted: { color: colors.textMuted, marginBottom: spacing.md },
  title: { fontSize: fontSize.title, fontWeight: '700', color: colors.text, marginBottom: spacing.lg },
  btn: { backgroundColor: colors.primary, paddingVertical: spacing.md, paddingHorizontal: spacing.lg, borderRadius: 8 },
  btnText: { color: '#fff', fontWeight: '600' },
  menuItem: { paddingVertical: spacing.md, borderBottomWidth: 1, borderBottomColor: colors.border },
  menuText: { fontSize: fontSize.lg, color: colors.text },
  logout: { borderBottomWidth: 0, marginTop: spacing.lg },
  logoutText: { fontSize: fontSize.lg, color: colors.danger, fontWeight: '600' },
});
