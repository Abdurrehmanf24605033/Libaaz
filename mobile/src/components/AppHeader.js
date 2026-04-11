import React, { useState } from 'react';
import { View, Text, Image, TouchableOpacity, StyleSheet, Modal, Pressable, TextInput } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import Ionicons from '@expo/vector-icons/Ionicons';
import { colors, spacing, fontSize } from '../theme';
import { API_BASE } from '../config';

const LOGO_URI = API_BASE.replace(/\/api\/?$/, '') + '/static/img/libaaz-logo.png';
const ORANGE = '#D17842';

export default function AppHeader({ cartCount = 0, wishlistCount = 0, compareCount = 0, onRefresh, onSearch }) {
  const navigation = useNavigation();
  const insets = useSafeAreaInsets();
  const [menuOpen, setMenuOpen] = useState(false);
  const [logoError, setLogoError] = useState(false);
  const [searchText, setSearchText] = useState('');

  const closeMenu = () => setMenuOpen(false);
  const go = (name, params = {}) => {
    closeMenu();
    if (name === 'MainTabs') navigation.navigate('MainTabs', params);
    else navigation.navigate(name, params);
  };

  return (
    <View style={[styles.header, { paddingTop: Math.max(insets.top, 8) }]}>
      {/* Hamburger menu button */}
      <TouchableOpacity onPress={() => setMenuOpen(true)} style={styles.iconBtn}>
        <Ionicons name="menu" size={24} color={colors.text} />
      </TouchableOpacity>

      {/* Rounded search bar in the center */}
      <View style={styles.searchBar}>
        <Ionicons name="search-outline" size={16} color={searchText.length > 0 ? ORANGE : '#AEAEAE'} />
        <TextInput
          style={styles.searchInput}
          placeholder="Search products..."
          placeholderTextColor="#AEAEAE"
          value={searchText}
          onChangeText={(t) => {
            setSearchText(t);
            if (onSearch) onSearch(t);
          }}
          returnKeyType="search"
        />
        {searchText.length > 0 && (
          <TouchableOpacity onPress={() => { setSearchText(''); if (onSearch) onSearch(''); }}>
            <Ionicons name="close-outline" size={16} color="#AEAEAE" />
          </TouchableOpacity>
        )}
      </View>

      {/* Cart icon on right */}
      <TouchableOpacity onPress={() => go('MainTabs', { screen: 'Cart' })} style={styles.iconBtn}>
        <Ionicons name="cart-outline" size={24} color={colors.text} />
        {cartCount > 0 && (
          <View style={styles.badge}>
            <Text style={styles.badgeText}>{cartCount}</Text>
          </View>
        )}
      </TouchableOpacity>

      {/* Side drawer */}
      <Modal visible={menuOpen} transparent animationType="fade">
        <Pressable style={styles.modalOverlay} onPress={closeMenu}>
          <Pressable style={styles.drawer} onPress={(e) => e.stopPropagation()}>
            <View style={styles.drawerLogoWrap}>
              {!logoError ? (
                <Image source={{ uri: LOGO_URI }} style={styles.drawerLogoImg} resizeMode="contain" onError={() => setLogoError(true)} />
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
            <TouchableOpacity style={styles.drawerItem} onPress={() => go('MainTabs', { screen: 'Account' })}>
              <Ionicons name="person-outline" size={20} color={colors.text} />
              <Text style={styles.drawerItemText}>Account</Text>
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
    minHeight: 56,
    paddingBottom: 10,
    paddingHorizontal: spacing.sm,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#f1f5f9',
    gap: 8,
  },
  iconBtn: { padding: 8, position: 'relative' },
  searchBar: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#F3F3F3',
    borderRadius: 20,
    paddingHorizontal: 12,
    paddingVertical: 7,
    gap: 6,
  },
  searchInput: {
    flex: 1,
    fontSize: 14,
    color: '#252A32',
    padding: 0,
  },
  badge: {
    position: 'absolute',
    top: 2,
    right: 2,
    minWidth: 14,
    height: 14,
    borderRadius: 7,
    backgroundColor: '#D17842',
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 3,
  },
  badgeText: { color: '#fff', fontSize: 9, fontWeight: '700' },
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
  drawerLogoWrap: { alignItems: 'center', marginBottom: spacing.md },
  drawerLogoImg: { width: 140, height: 44 },
  drawerLogoText: { fontSize: 22, fontWeight: '700', color: '#D17842' },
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
