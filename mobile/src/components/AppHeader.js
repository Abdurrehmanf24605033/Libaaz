import React, { useState } from 'react';
import { View, Text, Image, TouchableOpacity, StyleSheet, Modal, Pressable } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import Ionicons from '@expo/vector-icons/Ionicons';
import { colors, spacing, fontSize } from '../theme';
import { API_BASE } from '../config';

const LOGO_URI = API_BASE.replace(/\/api\/?$/, '') + '/static/img/libaaz-logo.png';

export default function AppHeader({ cartCount = 0, wishlistCount = 0, compareCount = 0, onRefresh }) {
  const navigation = useNavigation();
  const insets = useSafeAreaInsets();
  const [menuOpen, setMenuOpen] = useState(false);
  const [logoError, setLogoError] = useState(false);

  const closeMenu = () => setMenuOpen(false);

  const go = (name, params = {}) => {
    closeMenu();
    if (name === 'MainTabs') navigation.navigate('MainTabs', params);
    else navigation.navigate(name, params);
  };

  return (
    <View style={[styles.header, { paddingTop: Math.max(insets.top, 8) }]}>
      <TouchableOpacity onPress={() => setMenuOpen(true)} style={styles.iconBtn} accessibilityLabel="Menu">
        <Ionicons name="menu" size={24} color={colors.text} />
      </TouchableOpacity>
      <TouchableOpacity onPress={() => go('MainTabs')} style={styles.logoWrap}>
        {!logoError ? (
          <Image source={{ uri: LOGO_URI }} style={styles.logoImg} resizeMode="contain" onError={() => setLogoError(true)} />
        ) : (
          <Text style={styles.logo}>Libaaz</Text>
        )}
      </TouchableOpacity>

      <Modal visible={menuOpen} transparent animationType="fade">
        <Pressable style={styles.modalOverlay} onPress={closeMenu}>
          <Pressable style={styles.drawer} onPress={(e) => e.stopPropagation()}>
            <View style={styles.drawerLogoWrap}>
              {!logoError ? (
                <Image source={{ uri: LOGO_URI }} style={styles.drawerLogoImg} resizeMode="contain" />
              ) : (
                <Text style={styles.drawerLogoText}>Libaaz</Text>
              )}
            </View>
            <View style={styles.drawerHeader}>
              <Text style={styles.drawerTitle}>Menu</Text>
              <TouchableOpacity onPress={closeMenu}>
                <Ionicons name="close" size={24} color={colors.text} />
              </TouchableOpacity>
            </View>
            <TouchableOpacity style={styles.drawerItem} onPress={() => go('MainTabs', { screen: 'Home' })}>
              <Ionicons name="home-outline" size={20} color={colors.text} />
              <Text style={styles.drawerItemText}>Home</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.drawerItem} onPress={() => go('MainTabs', { screen: 'Shop' })}>
              <Ionicons name="apps-outline" size={20} color={colors.text} />
              <Text style={styles.drawerItemText}>Shop</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.drawerItem} onPress={() => go('MainTabs', { screen: 'Cart' })}>
              <Ionicons name="cart-outline" size={20} color={colors.text} />
              <Text style={styles.drawerItemText}>Cart</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.drawerItem} onPress={() => go('MainTabs', { screen: 'Wishlist' })}>
              <Ionicons name="heart-outline" size={20} color={colors.text} />
              <Text style={styles.drawerItemText}>Wishlist</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.drawerItem} onPress={() => go('MainTabs', { screen: 'Compare' })}>
              <Ionicons name="swap-horizontal-outline" size={20} color={colors.text} />
              <Text style={styles.drawerItemText}>Compare</Text>
            </TouchableOpacity>
          </Pressable>
        </Pressable>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    minHeight: 56,
    paddingBottom: 10,
    paddingHorizontal: spacing.sm,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#f1f5f9',
  },
  iconBtn: { padding: spacing.sm, position: 'relative' },
  logoWrap: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  logoImg: { width: 120, height: 38 },
  logo: { fontSize: 20, fontWeight: '700', color: colors.primary },
  drawerLogoWrap: { alignItems: 'center', marginBottom: spacing.md },
  drawerLogoImg: { width: 140, height: 44 },
  drawerLogoText: { fontSize: 22, fontWeight: '700', color: colors.primary },
  icons: { flexDirection: 'row', alignItems: 'center' },
  badge: {
    position: 'absolute',
    top: 0,
    right: 0,
    minWidth: 14,
    height: 14,
    borderRadius: 7,
    backgroundColor: colors.primary,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 4,
  },
  badgeText: { color: '#fff', fontSize: 10, fontWeight: '700' },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.4)',
    justifyContent: 'center',
    alignItems: 'flex-start',
  },
  drawer: {
    width: 280,
    maxWidth: '85%',
    backgroundColor: '#fff',
    borderTopRightRadius: 12,
    borderBottomRightRadius: 12,
    paddingVertical: spacing.md,
    paddingHorizontal: spacing.lg,
  },
  drawerHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: spacing.lg,
    paddingBottom: spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },
  drawerTitle: { fontSize: fontSize.xl, fontWeight: '700', color: colors.text },
  drawerItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.md,
    paddingVertical: spacing.md,
  },
  drawerItemText: { fontSize: fontSize.lg, color: colors.text },
});
