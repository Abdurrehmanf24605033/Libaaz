import React, { useState, useEffect } from 'react';
import { View, Text, ScrollView, Image, TouchableOpacity, StyleSheet, Alert } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { getWishlist, removeFromWishlist, addToCart, mediaUrl } from '../api';
import { colors, spacing, fontSize } from '../theme';
import { useHeaderRefresh } from '../contexts/HeaderRefreshContext';

const THUMB = 64;

export default function WishlistScreen() {
  const navigation = useNavigation();
  const onHeaderRefresh = useHeaderRefresh();
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    try {
      const list = await getWishlist();
      setProducts(Array.isArray(list) ? list : []);
      onHeaderRefresh?.();
    } catch (_) {
      setProducts([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const remove = async (productId) => {
    try {
      await removeFromWishlist(productId);
      load();
    } catch (_) {
      Alert.alert('Error', 'Could not remove from wishlist.');
    }
  };

  const addToCartAndGo = async (productId) => {
    try {
      await addToCart(productId, 1);
      Alert.alert('Added', 'Product added to cart.', [
        { text: 'OK', onPress: () => navigation.navigate('Cart') },
      ]);
    } catch (_) {
      Alert.alert('Error', 'Could not add to cart.');
    }
  };

  if (loading) return <View style={styles.centered}><Text style={styles.muted}>Loading...</Text></View>;

  if (products.length === 0) {
    return (
      <View style={styles.centered}>
        <Text style={styles.muted}>Your wishlist is empty.</Text>
        <TouchableOpacity style={styles.btn} onPress={() => navigation.navigate('Shop')}>
          <Text style={styles.btnText}>Browse Shop</Text>
        </TouchableOpacity>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <ScrollView style={styles.scroll} contentContainerStyle={styles.content}>
        {products.map((product) => {
          const canAdd = product?.is_available && (Number(product?.stock) || 0) > 0;
          return (
            <View key={product.id} style={styles.row}>
              <TouchableOpacity onPress={() => navigation.navigate('ProductDetail', { productId: product.id })}>
                <Image
                  source={{ uri: product?.images ? mediaUrl(product.images) : 'https://via.placeholder.com/64' }}
                  style={styles.thumb}
                />
              </TouchableOpacity>
              <View style={styles.info}>
                <Text style={styles.name} numberOfLines={2}>{product?.product_name}</Text>
                <Text style={styles.price}>${Number(product?.price || 0).toFixed(2)}</Text>
                <Text style={styles.stock}>
                  {canAdd ? `In stock (${product.stock})` : 'Out of stock'}
                </Text>
                <View style={styles.actions}>
                  {canAdd && (
                    <TouchableOpacity style={styles.addBtn} onPress={() => addToCartAndGo(product.id)}>
                      <Text style={styles.addBtnText}>Add to Cart</Text>
                    </TouchableOpacity>
                  )}
                  <TouchableOpacity onPress={() => remove(product.id)}>
                    <Text style={styles.removeText}>Remove</Text>
                  </TouchableOpacity>
                </View>
              </View>
            </View>
          );
        })}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  scroll: { flex: 1 },
  content: { padding: spacing.md },
  centered: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: spacing.lg },
  muted: { color: colors.textMuted, marginBottom: spacing.md },
  btn: { backgroundColor: colors.primary, paddingVertical: spacing.md, paddingHorizontal: spacing.lg, borderRadius: 8 },
  btnText: { color: '#fff', fontWeight: '600' },
  row: { flexDirection: 'row', paddingVertical: spacing.sm, borderBottomWidth: 1, borderBottomColor: colors.border },
  thumb: { width: THUMB, height: THUMB, borderRadius: 8, marginRight: spacing.sm },
  info: { flex: 1 },
  name: { fontSize: fontSize.md, fontWeight: '600', color: colors.text, marginBottom: 2 },
  price: { fontSize: fontSize.sm, fontWeight: '600', color: colors.primary, marginBottom: 2 },
  stock: { fontSize: fontSize.sm, color: colors.textMuted, marginBottom: spacing.sm },
  actions: { flexDirection: 'row', alignItems: 'center', gap: spacing.sm },
  addBtn: { backgroundColor: colors.primary, paddingVertical: 6, paddingHorizontal: spacing.sm, borderRadius: 6 },
  addBtnText: { color: '#fff', fontSize: fontSize.sm, fontWeight: '600' },
  removeText: { color: colors.danger, fontSize: fontSize.sm },
});
