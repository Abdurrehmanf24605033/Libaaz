import React, { useState, useEffect } from 'react';
import { View, Text, ScrollView, Image, TouchableOpacity, StyleSheet, Alert } from 'react-native';
import { useRoute, useNavigation } from '@react-navigation/native';
import Ionicons from '@expo/vector-icons/Ionicons';
import { getProduct, addToCart, addToWishlist, removeFromWishlist, getWishlist, getCompare, addToCompare, removeFromCompare } from '../api';
import { mediaUrl } from '../api';
import { colors, spacing, fontSize } from '../theme';
import { useToast } from '../contexts/ToastContext';

export default function ProductDetailScreen({ onCartUpdate }) {
  const route = useRoute();
  const navigation = useNavigation();
  const { showToast } = useToast();
  const id = route.params?.id;
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [qty, setQty] = useState(1);
  const [adding, setAdding] = useState(false);
  const [inWishlist, setInWishlist] = useState(false);
  const [inCompare, setInCompare] = useState(false);

  useEffect(() => {
    if (!id) return;
    getProduct(id)
      .then(setProduct)
      .catch(() => setProduct(null))
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => {
    if (!product) return;
    getWishlist()
      .then((list) => setInWishlist(Array.isArray(list) && list.some((p) => p.id === product.id)))
      .catch(() => {});
    getCompare()
      .then((data) => {
        const list = Array.isArray(data) ? data : (data?.products || []);
        setInCompare(list.some((p) => p.id === product.id));
      })
      .catch(() => {});
  }, [product]);

  const toggleWishlist = async () => {
    try {
      if (inWishlist) {
        await removeFromWishlist(product.id);
        setInWishlist(false);
        showToast('wishlist_remove');
      } else {
        await addToWishlist(product.id);
        setInWishlist(true);
        showToast('wishlist');
      }
      onCartUpdate?.();
    } catch (_) {
      showToast('error');
    }
  };

  const toggleCompare = async () => {
    try {
      if (inCompare) {
        await removeFromCompare(product.id);
        setInCompare(false);
        showToast('compare_remove');
      } else {
        await addToCompare(product.id);
        setInCompare(true);
        showToast('compare');
      }
      onCartUpdate?.();
    } catch (_) {
      showToast('error');
    }
  };

  const handleAddToCart = async () => {
    if (!product || (product.stock || 0) < 1) return;
    setAdding(true);
    try {
      await addToCart(product.id, qty);
      if (onCartUpdate) onCartUpdate();
      showToast('cart');
    } catch (e) {
      Alert.alert('Error', e.response?.data?.detail || 'Could not add to cart.');
    }
    setAdding(false);
  };

  if (loading) return <View style={styles.centered}><Text style={styles.muted}>Loading...</Text></View>;
  if (!product) return <View style={styles.centered}><Text style={styles.muted}>Product not found.</Text></View>;

  const imageUri = product.images ? mediaUrl(product.images) : 'https://via.placeholder.com/400';
  const canAdd = product.is_available && (Number(product.stock) || 0) >= qty;

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <View style={styles.imageWrap}>
        <Image source={{ uri: imageUri }} style={styles.image} resizeMode="cover" />
        <View style={styles.actionBtns}>
          <TouchableOpacity style={styles.iconActionBtn} onPress={toggleWishlist}>
            <Ionicons name={inWishlist ? 'heart' : 'heart-outline'} size={24} color={inWishlist ? colors.danger : colors.text} />
          </TouchableOpacity>
          <TouchableOpacity style={styles.iconActionBtn} onPress={toggleCompare}>
            <Ionicons name="swap-horizontal-outline" size={24} color={inCompare ? colors.primary : colors.text} />
          </TouchableOpacity>
        </View>
      </View>
      <View style={styles.body}>
        <Text style={styles.category}>{product.category?.category_name}</Text>
        <Text style={styles.title}>{product.product_name}</Text>
        <Text style={styles.price}>${Number(product.price).toFixed(2)}</Text>
        <Text style={styles.desc}>{product.description || 'No description.'}</Text>
        <Text style={styles.stock}>Stock: {(product.stock || 0) > 0 ? product.stock : 'Out of stock'}</Text>
        <View style={styles.row}>
          <Text style={styles.label}>Qty:</Text>
          <View style={styles.qtyRow}>
            <TouchableOpacity onPress={() => setQty((x) => Math.max(1, x - 1))} style={styles.qtyBtn}>
              <Ionicons name="remove" size={20} color={colors.primary} />
            </TouchableOpacity>
            <Text style={styles.qtyText}>{qty}</Text>
            <TouchableOpacity onPress={() => setQty((x) => Math.min(10, (product.stock || 0) || 10, x + 1))} style={styles.qtyBtn}>
              <Ionicons name="add" size={20} color={colors.primary} />
            </TouchableOpacity>
          </View>
        </View>
        <TouchableOpacity
          style={[styles.addBtn, (!canAdd || adding) && styles.addBtnDisabled]}
          onPress={handleAddToCart}
          disabled={!canAdd || adding}
        >
          <Text style={styles.addBtnText}>{adding ? 'Adding...' : 'Add to cart'}</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  content: { paddingBottom: spacing.xl },
  centered: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: spacing.lg },
  muted: { color: colors.textMuted },
  imageWrap: { position: 'relative', backgroundColor: colors.cardBg },
  image: { width: '100%', height: 320 },
  actionBtns: { position: 'absolute', top: spacing.md, right: spacing.md, flexDirection: 'row', gap: spacing.sm },
  iconActionBtn: { padding: spacing.sm },
  body: { padding: spacing.md },
  category: { fontSize: fontSize.sm, color: colors.textMuted, marginBottom: 4 },
  title: { fontSize: fontSize.title, fontWeight: '700', color: colors.text, marginBottom: spacing.sm },
  price: { fontSize: 24, fontWeight: '700', color: colors.primary, marginBottom: spacing.sm },
  desc: { fontSize: fontSize.md, color: colors.text, marginBottom: spacing.sm },
  stock: { fontSize: fontSize.sm, color: colors.textMuted, marginBottom: spacing.md },
  row: { flexDirection: 'row', alignItems: 'center', marginBottom: spacing.md },
  label: { marginRight: spacing.sm, fontSize: fontSize.lg },
  qtyRow: { flexDirection: 'row', alignItems: 'center' },
  qtyBtn: { padding: spacing.sm },
  qtyText: { fontSize: fontSize.lg, fontWeight: '600', marginHorizontal: spacing.sm, minWidth: 24, textAlign: 'center' },
  addBtn: { backgroundColor: colors.primary, paddingVertical: spacing.md, borderRadius: 8, alignItems: 'center' },
  addBtnDisabled: { backgroundColor: colors.border, opacity: 0.7 },
  addBtnText: { color: '#fff', fontWeight: '600', fontSize: fontSize.lg },
});
