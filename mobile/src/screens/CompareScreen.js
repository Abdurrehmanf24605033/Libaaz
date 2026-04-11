import React, { useState, useCallback } from 'react';
import {
  View, Text, ScrollView, Image, TouchableOpacity,
  StyleSheet, ActivityIndicator, Alert,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useNavigation, useFocusEffect } from '@react-navigation/native';
import { LinearGradient } from 'expo-linear-gradient';
import Ionicons from '@expo/vector-icons/Ionicons';
import { getCompare, removeFromCompare, addToCart, mediaUrl } from '../api';
import { useHeaderRefresh } from '../contexts/HeaderRefreshContext';
import { COLORS, FONTFAMILY } from '../sellify-theme';

const ORANGE = '#D17842';

function CompareItem({ product, onRemove, onAddToCart, onViewDetail }) {
  const imageUri = product?.images
    ? mediaUrl(product.images)
    : 'https://via.placeholder.com/150';
  const canAdd = product?.is_available && (Number(product?.stock) || 0) > 0;
  const rating = Number(product?.average_rating || 0).toFixed(1);

  return (
    <LinearGradient
      start={{ x: 0, y: 0 }}
      end={{ x: 1, y: 1 }}
      colors={['#FFFFFF', '#FFFFFF']}
      style={styles.item}>
      <TouchableOpacity onPress={onViewDetail} activeOpacity={0.85}>
        <Image source={{ uri: imageUri }} style={styles.image} resizeMode="cover" />
      </TouchableOpacity>

      <View style={styles.info}>
        <TouchableOpacity onPress={onViewDetail}>
          <Text style={styles.name} numberOfLines={2}>{product?.product_name}</Text>
        </TouchableOpacity>
        <Text style={styles.category}>
          {product?.category?.category_name ?? ''}
        </Text>

        {/* Rating */}
        <View style={styles.ratingRow}>
          <Ionicons name="star" size={13} color={ORANGE} />
          <Text style={styles.ratingText}>{rating}</Text>
          {canAdd ? (
            <Text style={styles.inStock}>· In stock ({product.stock})</Text>
          ) : (
            <Text style={styles.outOfStockBadge}>· Out of stock</Text>
          )}
        </View>

        <View style={styles.priceRow}>
          <Text style={styles.price}>
            $ <Text style={styles.priceNum}>{Number(product?.price || 0).toFixed(2)}</Text>
          </Text>
        </View>

        <View style={styles.actionRow}>
          {canAdd ? (
            <TouchableOpacity style={styles.addBtn} onPress={onAddToCart}>
              <Ionicons name="cart-outline" size={16} color="#fff" />
              <Text style={styles.addBtnText}>Add to Cart</Text>
            </TouchableOpacity>
          ) : (
            <View style={styles.outOfStockBox}>
              <Text style={styles.outOfStockText}>Out of stock</Text>
            </View>
          )}
          <TouchableOpacity style={styles.removeBtn} onPress={onRemove}>
            <Ionicons name="trash-outline" size={18} color="#E74C3C" />
          </TouchableOpacity>
        </View>
      </View>
    </LinearGradient>
  );
}

export default function CompareScreen() {
  const navigation = useNavigation();
  const onHeaderRefresh = useHeaderRefresh();
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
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

  useFocusEffect(useCallback(() => { load(); }, []));

  const handleRemove = async (productId) => {
    try {
      await removeFromCompare(productId);
      setProducts(prev => prev.filter(p => p.id !== productId));
      onHeaderRefresh?.();
    } catch (_) {
      Alert.alert('Error', 'Could not remove from compare.');
    }
  };

  const handleAddToCart = async (productId) => {
    try {
      await addToCart(productId, 1);
      Alert.alert('Added', 'Product added to cart.', [
        { text: 'Go to Cart', onPress: () => navigation.navigate('MainTabs', { screen: 'Cart' }) },
        { text: 'Continue', style: 'cancel' },
      ]);
    } catch (_) {
      Alert.alert('Error', 'Could not add to cart.');
    }
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.screen}>
        <View style={styles.centered}>
          <ActivityIndicator size="large" color={ORANGE} />
        </View>
      </SafeAreaView>
    );
  }

  if (products.length === 0) {
    return (
      <SafeAreaView style={styles.screen}>
        <View style={styles.centered}>
          <Ionicons name="swap-horizontal-outline" size={60} color="#E8D5C8" />
          <Text style={styles.emptyTitle}>Nothing to Compare</Text>
          <Text style={styles.emptyMuted}>Add products to compare them side by side</Text>
          <TouchableOpacity
            style={styles.browseBtn}
            onPress={() => navigation.navigate('MainTabs', { screen: 'Home' })}>
            <Text style={styles.browseBtnText}>Browse Products</Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.screen}>
      <ScrollView showsVerticalScrollIndicator={false} contentContainerStyle={styles.scroll}>
        <Text style={styles.heading}>Compare ({products.length})</Text>
        <View style={styles.list}>
          {products.map(product => (
            <CompareItem
              key={product.id}
              product={product}
              onRemove={() => handleRemove(product.id)}
              onAddToCart={() => handleAddToCart(product.id)}
              onViewDetail={() => navigation.navigate('ProductDetail', { id: product.id })}
            />
          ))}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: '#F3F3F3' },
  scroll: { padding: 16, paddingBottom: 30 },
  heading: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 20,
    color: '#0C0F14',
    marginBottom: 16,
    paddingHorizontal: 4,
  },
  list: { gap: 16 },

  // Cart-style item card
  item: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 12,
    gap: 14,
    borderRadius: 24,
    borderWidth: 1.5,
    borderColor: '#F0E8DF',
    backgroundColor: '#fff',
    shadowColor: '#000',
    shadowOpacity: 0.05,
    shadowRadius: 6,
    elevation: 2,
  },
  image: {
    width: 120,
    height: 120,
    borderRadius: 18,
    backgroundColor: '#F8F4F0',
  },
  info: {
    flex: 1,
    alignSelf: 'stretch',
    justifyContent: 'space-between',
  },
  name: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 15,
    color: '#0C0F14',
  },
  category: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 11,
    color: '#AEAEAE',
    marginTop: 2,
  },
  ratingRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    marginTop: 4,
  },
  ratingText: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 12,
    color: '#0C0F14',
  },
  inStock: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 11,
    color: '#27AE60',
  },
  outOfStockBadge: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 11,
    color: '#E74C3C',
  },
  priceRow: { marginTop: 4 },
  price: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 17,
    color: ORANGE,
  },
  priceNum: {
    color: '#0C0F14',
  },
  actionRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    marginTop: 10,
  },
  addBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: ORANGE,
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderRadius: 10,
  },
  addBtnText: {
    color: '#fff',
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 12,
  },
  outOfStockBox: {
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderRadius: 10,
    backgroundColor: '#F3F3F3',
    borderWidth: 1,
    borderColor: '#E0E0E0',
  },
  outOfStockText: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 12,
    color: '#AEAEAE',
  },
  removeBtn: {
    padding: 8,
    borderRadius: 10,
    backgroundColor: '#FFF0EE',
    borderWidth: 1,
    borderColor: '#F9D6D2',
  },

  // Empty state
  centered: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: 32 },
  emptyTitle: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: '#0C0F14',
    marginTop: 16,
  },
  emptyMuted: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 13,
    color: '#AEAEAE',
    marginTop: 6,
    marginBottom: 20,
    textAlign: 'center',
  },
  browseBtn: {
    backgroundColor: ORANGE,
    paddingVertical: 12,
    paddingHorizontal: 28,
    borderRadius: 12,
  },
  browseBtnText: {
    color: '#fff',
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 14,
  },
});
