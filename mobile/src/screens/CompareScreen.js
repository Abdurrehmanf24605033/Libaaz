import React, { useState, useEffect } from 'react';
import { View, Text, ScrollView, Image, TouchableOpacity, StyleSheet, Alert, Dimensions } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import Ionicons from '@expo/vector-icons/Ionicons';
import { getCompare, removeFromCompare, addToCart, mediaUrl } from '../api';
import { colors, spacing, fontSize } from '../theme';
import { useHeaderRefresh } from '../contexts/HeaderRefreshContext';

const { width: SCREEN_WIDTH } = Dimensions.get('window');
const CARD_GAP = spacing.sm;
const CARD_WIDTH = (SCREEN_WIDTH - spacing.md * 2 - CARD_GAP) / 2;

export default function CompareScreen() {
  const navigation = useNavigation();
  const onHeaderRefresh = useHeaderRefresh();
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    try {
      const data = await getCompare();
      const list = Array.isArray(data) ? data : (data?.products || []);
      setProducts(list);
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
      await removeFromCompare(productId);
      load();
    } catch (_) {
      Alert.alert('Error', 'Could not remove from compare.');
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
        <Text style={styles.muted}>Your compare list is empty.</Text>
        <TouchableOpacity style={styles.btn} onPress={() => navigation.navigate('Shop')}>
          <Text style={styles.btnText}>Browse Shop</Text>
        </TouchableOpacity>
      </View>
    );
  }

  const rows = [];
  for (let i = 0; i < products.length; i += 2) {
    rows.push(products.slice(i, i + 2));
  }

  return (
    <View style={styles.container}>
      <ScrollView style={styles.scroll} contentContainerStyle={styles.content}>
        <Text style={styles.pageTitle}>Compare Products</Text>
        {rows.map((row, ri) => (
          <View key={ri} style={styles.cardRow}>
            {row.map((product) => {
              const canAdd = product?.is_available && (Number(product?.stock) || 0) > 0;
              return (
                <View key={product.id} style={styles.card}>
                  <TouchableOpacity onPress={() => navigation.navigate('ProductDetail', { id: product.id })} style={styles.cardImageWrap}>
                    <Image
                      source={{ uri: product?.images ? mediaUrl(product.images) : 'https://via.placeholder.com/200' }}
                      style={styles.cardImage}
                      resizeMode="cover"
                    />
                    <View style={styles.badge}>
                      <Text style={styles.badgeText}>In Compare</Text>
                    </View>
                  </TouchableOpacity>
                  <View style={styles.cardBody}>
                    <Text style={styles.cardCategory}>{product?.category?.category_name || ''}</Text>
                    <Text style={styles.cardName} numberOfLines={2}>{product?.product_name}</Text>
                    <Text style={styles.cardPrice}>${Number(product?.price || 0).toFixed(2)}</Text>
                    <Text style={styles.cardStock}>{canAdd ? `Stock: ${product.stock}` : 'Out of stock'}</Text>
                    {canAdd ? (
                      <TouchableOpacity style={styles.cartIconBtn} onPress={() => addToCartAndGo(product.id)}>
                        <Ionicons name="bag-add-outline" size={20} color="#fff" />
                      </TouchableOpacity>
                    ) : null}
                    <TouchableOpacity onPress={() => remove(product.id)} style={styles.removeLink}>
                      <Text style={styles.removeText}>Remove from compare</Text>
                    </TouchableOpacity>
                  </View>
                </View>
              );
            })}
            {row.length === 1 && <View style={styles.cardPlaceholder} />}
          </View>
        ))}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  scroll: { flex: 1 },
  content: { padding: spacing.md, paddingBottom: spacing.xl },
  pageTitle: { fontSize: fontSize.xl, fontWeight: '700', color: colors.text, marginBottom: spacing.md },
  centered: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: spacing.lg },
  muted: { color: colors.textMuted, marginBottom: spacing.md },
  btn: { backgroundColor: colors.primary, paddingVertical: spacing.md, paddingHorizontal: spacing.lg, borderRadius: 8 },
  btnText: { color: '#fff', fontWeight: '600' },
  cardRow: { flexDirection: 'row', gap: CARD_GAP, marginBottom: spacing.md },
  card: { width: CARD_WIDTH, backgroundColor: '#fff', borderRadius: 12, borderWidth: 1, borderColor: colors.border, overflow: 'hidden' },
  cardPlaceholder: { width: CARD_WIDTH },
  cardImageWrap: { position: 'relative' },
  cardImage: { width: CARD_WIDTH, height: CARD_WIDTH, backgroundColor: colors.cardBg },
  badge: { position: 'absolute', left: spacing.sm, top: spacing.sm, backgroundColor: colors.primaryLight, paddingHorizontal: 8, paddingVertical: 4, borderRadius: 8 },
  badgeText: { color: colors.primary, fontSize: 10, fontWeight: '600' },
  cardBody: { padding: spacing.sm },
  cardCategory: { fontSize: 10, color: colors.textMuted, marginBottom: 2 },
  cardName: { fontSize: fontSize.sm, fontWeight: '600', color: colors.text, marginBottom: 4 },
  cardPrice: { fontSize: fontSize.md, fontWeight: '700', color: colors.primary, marginBottom: 2 },
  cardStock: { fontSize: 10, color: colors.textMuted, marginBottom: spacing.sm },
  cartIconBtn: { width: 36, height: 36, borderRadius: 18, backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center', alignSelf: 'flex-start' },
  removeLink: { marginTop: 4 },
  removeText: { color: colors.danger, fontSize: fontSize.sm },
});
