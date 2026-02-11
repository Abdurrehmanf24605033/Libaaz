import React, { useState } from 'react';
import { View, Text, Image, TouchableOpacity, StyleSheet } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import Ionicons from '@expo/vector-icons/Ionicons';
import { colors, spacing, fontSize } from '../theme';
import { mediaUrl, addToCart, addToWishlist, addToCompare } from '../api';
import { useToast } from '../contexts/ToastContext';

function StarRating({ rating, reviewCount, size = 12 }) {
  const full = Math.floor(rating);
  const half = rating - full >= 0.5 ? 1 : 0;
  const empty = 5 - full - half;
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
      {[...Array(full)].map((_, i) => (
        <Ionicons key={`f${i}`} name="star" size={size} color={colors.star} />
      ))}
      {half ? <Ionicons name="star-half" size={size} color={colors.star} /> : null}
      {[...Array(empty)].map((_, i) => (
        <Ionicons key={`e${i}`} name="star-outline" size={size} color={colors.star} />
      ))}
      <Text style={[styles.rating, { marginLeft: 4, fontSize: size }]}>
        ({reviewCount})
      </Text>
    </View>
  );
}

export default function ProductCard({ product, onCartUpdate }) {
  const navigation = useNavigation();
  const { showToast } = useToast();
  const [adding, setAdding] = useState(false);
  const name = product?.product_name || '';
  const price = Number(product?.price) || 0;
  const category = product?.category?.category_name || '';
  const rating = Number(product?.average_rating) || 0;
  const reviewCount = Number(product?.review_count) || 0;
  const canAdd = product?.is_available && (Number(product?.stock) || 0) > 0;
  const imageUri = product?.images ? mediaUrl(product.images) : null;

  const handleAddToCart = async () => {
    if (!canAdd || adding) return;
    setAdding(true);
    try {
      await addToCart(product.id, 1);
      if (onCartUpdate) onCartUpdate();
      showToast('cart');
    } catch (_) {}
    setAdding(false);
  };

  const handleWishlist = async () => {
    try {
      await addToWishlist(product.id);
      if (onCartUpdate) onCartUpdate();
      showToast('wishlist');
    } catch (_) {}
  };

  const handleCompare = async () => {
    try {
      await addToCompare(product.id);
      if (onCartUpdate) onCartUpdate();
      showToast('compare');
    } catch (_) {}
  };

  const badge = !product?.is_available || (product?.stock || 0) <= 0
    ? 'Sold Out'
    : (product?.stock || 0) <= 10
    ? 'Low Stock'
    : 'Hot';

  return (
    <TouchableOpacity
      style={styles.card}
      onPress={() => navigation.navigate('ProductDetail', { id: product.id })}
      activeOpacity={0.9}
    >
      <View style={styles.imageWrap}>
        <Image
          source={{ uri: imageUri || 'https://via.placeholder.com/300x300' }}
          style={styles.image}
          resizeMode="cover"
        />
        <View style={[styles.badge, badge === 'Sold Out' && styles.badgeRed]}>
          <Text style={styles.badgeText}>{badge}</Text>
        </View>
      </View>
      <View style={styles.content}>
        <Text style={styles.category}>{category}</Text>
        <Text style={styles.title} numberOfLines={2}>{name}</Text>
        <View style={styles.ratingRow}>
          <StarRating rating={rating} reviewCount={reviewCount} />
        </View>
        <View style={styles.footer}>
          <Text style={styles.price}>${price}</Text>
          <View style={styles.iconRow}>
            <TouchableOpacity style={styles.iconBtn} onPress={handleWishlist}>
              <Ionicons name="heart-outline" size={18} color={colors.primary} />
            </TouchableOpacity>
            <TouchableOpacity style={styles.iconBtn} onPress={handleCompare}>
              <Ionicons name="swap-horizontal-outline" size={18} color={colors.primary} />
            </TouchableOpacity>
            <TouchableOpacity
              style={[styles.cartBtn, !canAdd && styles.cartBtnDisabled]}
              onPress={handleAddToCart}
              disabled={!canAdd || adding}
            >
              <Ionicons name="bag-add-outline" size={18} color={canAdd ? colors.primary : colors.textMuted} />
            </TouchableOpacity>
          </View>
        </View>
      </View>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#fff',
    borderRadius: 16,
    borderWidth: 1.5,
    borderColor: colors.primaryLight,
    overflow: 'hidden',
    marginBottom: spacing.md,
  },
  imageWrap: { position: 'relative', backgroundColor: colors.cardBg },
  image: { width: '100%', height: 140 },
  badge: {
    position: 'absolute',
    left: spacing.sm,
    top: spacing.sm,
    backgroundColor: colors.primaryLight,
    paddingHorizontal: spacing.sm,
    paddingVertical: 4,
    borderRadius: 12,
  },
  badgeRed: { backgroundColor: colors.danger },
  badgeText: { color: colors.primary, fontSize: 10, fontWeight: '600' },
  content: { padding: spacing.sm },
  category: { fontSize: fontSize.sm, color: colors.textMuted, marginBottom: 2 },
  title: { fontSize: fontSize.md, fontWeight: '600', color: colors.text, marginBottom: 4 },
  ratingRow: { flexDirection: 'row', alignItems: 'center', marginBottom: spacing.sm },
  rating: { color: colors.textMuted },
  footer: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  price: { fontSize: fontSize.lg, fontWeight: '700', color: colors.primary },
  iconRow: { flexDirection: 'row', alignItems: 'center', gap: 4 },
  iconBtn: {
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: colors.primaryLight,
    alignItems: 'center',
    justifyContent: 'center',
  },
  cartBtn: {
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: colors.primaryLight,
    alignItems: 'center',
    justifyContent: 'center',
  },
  cartBtnDisabled: { backgroundColor: colors.border, opacity: 0.8 },
});
