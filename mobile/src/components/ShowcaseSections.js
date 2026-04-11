import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  Image,
  TouchableOpacity,
  StyleSheet,
  Animated,
  ScrollView,
} from 'react-native';
import Ionicons from '@expo/vector-icons/Ionicons';
import { useNavigation } from '@react-navigation/native';
import { colors, spacing, fontSize } from '../theme';
import { mediaUrl, addToCart, addToWishlist, addToCompare } from '../api';
import { useToast } from '../contexts/ToastContext';

const H_PAD = spacing.md;

// ─────────────────────────────────────────────────────────────────────────────
// BsCard  — Best Sellers / Trendy style
// Dark card, mint image block on LEFT, text on RIGHT,
// "+" corner button bottom-right (no icon circles)
// Mirrors the JSX BsCard exactly.
// ─────────────────────────────────────────────────────────────────────────────
function BsCard({ product, onCartUpdate, idx }) {
  const navigation = useNavigation();
  const { showToast } = useToast();
  const [adding, setAdding] = useState(false);
  const fadeAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    Animated.timing(fadeAnim, {
      toValue: 1, duration: 300, delay: idx * 60, useNativeDriver: true,
    }).start();
  }, []);

  const name     = product?.product_name || '';
  const price    = Number(product?.price) || 0;
  const category = product?.category?.category_name || '';
  const canAdd   = product?.is_available && (Number(product?.stock) || 0) > 0;
  const imgUri   = product?.images ? mediaUrl(product.images) : null;

  const handleCart = async () => {
    if (!canAdd || adding) return;
    setAdding(true);
    try { await addToCart(product.id, 1); if (onCartUpdate) onCartUpdate(); showToast('cart'); }
    catch (_) {}
    setAdding(false);
  };

  return (
    <Animated.View style={{ opacity: fadeAnim }}>
      <TouchableOpacity
        style={bs.card}
        onPress={() => navigation.navigate('ProductDetail', { id: product.id })}
        activeOpacity={0.88}
      >
        {/* LEFT — mint image block */}
        <View style={bs.imgBlock}>
          <Image
            source={{ uri: imgUri || 'https://via.placeholder.com/300x300' }}
            style={bs.img}
            resizeMode="cover"
          />
        </View>

        {/* RIGHT — text info */}
        <View style={bs.info}>
          <Text style={bs.category}>{category}</Text>
          <Text style={bs.name} numberOfLines={2}>{name}</Text>
          <Text style={bs.price}>${price}</Text>
        </View>

        {/* "+" corner button — mint, bottom-right, dark icon */}
        <TouchableOpacity
          style={[bs.cornerBtn, !canAdd && bs.cornerBtnOff]}
          onPress={handleCart}
          disabled={!canAdd || adding}
        >
          <Ionicons name="add" size={22} color={canAdd ? colors.primary : colors.textMuted} />
        </TouchableOpacity>
      </TouchableOpacity>
    </Animated.View>
  );
}

// ─────────────────────────────────────────────────────────────────────────────
// NaCard  — New Arrivals style
// Same dark card + mint image block, but TALLER and uses 3 icon
// circle buttons (heart / compare / bag) instead of the corner "+"
// Mirrors the JSX NaCard exactly.
// ─────────────────────────────────────────────────────────────────────────────
function NaCard({ product, onCartUpdate, idx }) {
  const navigation = useNavigation();
  const { showToast } = useToast();
  const [adding, setAdding] = useState(false);
  const fadeAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    Animated.timing(fadeAnim, {
      toValue: 1, duration: 300, delay: idx * 60, useNativeDriver: true,
    }).start();
  }, []);

  const name     = product?.product_name || '';
  const price    = Number(product?.price) || 0;
  const category = product?.category?.category_name || '';
  const canAdd   = product?.is_available && (Number(product?.stock) || 0) > 0;
  const imgUri   = product?.images ? mediaUrl(product.images) : null;

  const handleCart    = async () => {
    if (!canAdd || adding) return;
    setAdding(true);
    try { await addToCart(product.id, 1); if (onCartUpdate) onCartUpdate(); showToast('cart'); }
    catch (_) {}
    setAdding(false);
  };
  const handleWish    = async () => { try { await addToWishlist(product.id); if (onCartUpdate) onCartUpdate(); showToast('wishlist'); } catch (_) {} };
  const handleCompare = async () => { try { await addToCompare(product.id);  if (onCartUpdate) onCartUpdate(); showToast('compare');  } catch (_) {} };

  return (
    <Animated.View style={{ opacity: fadeAnim }}>
      <TouchableOpacity
        style={na.card}
        onPress={() => navigation.navigate('ProductDetail', { id: product.id })}
        activeOpacity={0.88}
      >
        {/* LEFT — mint image block (taller) */}
        <View style={na.imgBlock}>
          <Image
            source={{ uri: imgUri || 'https://via.placeholder.com/300x300' }}
            style={na.img}
            resizeMode="cover"
          />
        </View>

        {/* RIGHT */}
        <View style={na.info}>
          <Text style={na.category}>{category}</Text>
          <Text style={na.name} numberOfLines={2}>{name}</Text>
          <Text style={na.price}>${price}</Text>
        </View>

        {/* 3 icon buttons — mint circles, bottom-right */}
        <View style={na.actions}>
          <TouchableOpacity style={na.iconBtn} onPress={handleCart} disabled={!canAdd || adding}>
            <Ionicons name="bag-add-outline" size={13} color={canAdd ? colors.primary : colors.textMuted} />
          </TouchableOpacity>
          <TouchableOpacity style={na.iconBtn} onPress={handleCompare}>
            <Ionicons name="swap-horizontal-outline" size={13} color={colors.primary} />
          </TouchableOpacity>
          <TouchableOpacity style={na.iconBtn} onPress={handleWish}>
            <Ionicons name="heart-outline" size={13} color={colors.primary} />
          </TouchableOpacity>
        </View>
      </TouchableOpacity>
    </Animated.View>
  );
}

// ─── Section ──────────────────────────────────────────────────────────────────

function ShowcaseSection({ section, onCartUpdate }) {
  // 'new_arrivals' uses the NaCard (3 icon buttons),
  // everything else uses the BsCard (corner "+" button)
  const useNa = section.id === 'new_arrivals';

  return (
    <View style={sec.wrap}>
      {/* Header */}
      <View style={sec.header}>
        <View style={sec.left}>
          <View style={[sec.bar, { backgroundColor: section.accent }]} />
          <View>
            <View style={sec.titleRow}>
              <Ionicons name={section.icon} size={16} color={section.accent} />
              <Text style={sec.label}>{section.label}</Text>
            </View>
            <Text style={sec.sub}>{section.products.length} items</Text>
          </View>
        </View>
        <TouchableOpacity activeOpacity={0.7}>
          <Text style={[sec.seeAll, { color: section.accent }]}>See All →</Text>
        </TouchableOpacity>
      </View>

      {/* Thin accent divider */}
      <View style={[sec.divider, { backgroundColor: section.accent }]} />

      {/* Horizontal scroll */}
      <ScrollView
        horizontal
        showsHorizontalScrollIndicator={false}
        contentContainerStyle={sec.scroll}
        nestedScrollEnabled
      >
        {section.products.map((p, i) =>
          useNa
            ? <NaCard key={p.id} product={p} onCartUpdate={onCartUpdate} idx={i} />
            : <BsCard key={p.id} product={p} onCartUpdate={onCartUpdate} idx={i} />,
        )}
      </ScrollView>
    </View>
  );
}

// ─── Export ───────────────────────────────────────────────────────────────────

export default function ShowcaseSections({ sections, onCartUpdate }) {
  if (!sections || sections.length === 0) return null;
  return (
    <View>
      {sections.map(s => (
        <ShowcaseSection key={s.id} section={s} onCartUpdate={onCartUpdate} />
      ))}
    </View>
  );
}

// ─── BsCard styles ────────────────────────────────────────────────────────────

const bs = StyleSheet.create({
  card: {
    width:           270,
    minHeight:       108,
    borderRadius:    24,
    backgroundColor: colors.primary,         // dark green bg
    flexDirection:   'row',
    alignItems:      'stretch',
    overflow:        'hidden',
    shadowColor:     '#000',
    shadowOffset:    { width: 0, height: 4 },
    shadowOpacity:   0.20,
    shadowRadius:    10,
    elevation:       6,
    marginRight:     spacing.md,
  },
  imgBlock: {
    width:           108,
    margin:          10,
    backgroundColor: colors.primaryLight,    // mint block
    borderRadius:    18,
    overflow:        'hidden',
    flexShrink:      0,
  },
  img: { width: '100%', height: '100%' },
  info: {
    flex:        1,
    paddingTop:  14,
    paddingLeft: 8,
    paddingRight: 14,
    paddingBottom: 42,                        // space for corner button
    justifyContent: 'flex-start',
  },
  category: { fontSize: 10, color: colors.textOnDarkSub, marginBottom: 3 },
  name:     { fontSize: 15, fontWeight: '800', color: colors.white, lineHeight: 20, marginBottom: 5 },
  price:    { fontSize: 16, fontWeight: '900', color: colors.primaryLight },

  // "+" corner button — mint, bottom-right, curved inward
  cornerBtn: {
    position:        'absolute',
    bottom:          0,
    right:           0,
    width:           42,
    height:          42,
    backgroundColor: colors.primaryLight,
    alignItems:      'center',
    justifyContent:  'center',
    borderTopLeftRadius: 20,
    borderBottomRightRadius: 24,
  },
  cornerBtnOff: { opacity: 0.5 },
});

// ─── NaCard styles ────────────────────────────────────────────────────────────

const na = StyleSheet.create({
  card: {
    width:           285,
    minHeight:       120,
    borderRadius:    24,
    backgroundColor: colors.primary,
    flexDirection:   'row',
    alignItems:      'stretch',
    overflow:        'hidden',
    shadowColor:     '#000',
    shadowOffset:    { width: 0, height: 4 },
    shadowOpacity:   0.20,
    shadowRadius:    10,
    elevation:       6,
    marginRight:     spacing.md,
  },
  imgBlock: {
    width:           114,
    margin:          10,
    backgroundColor: colors.primaryLight,
    borderRadius:    18,
    overflow:        'hidden',
    flexShrink:      0,
  },
  img: { width: '100%', height: '100%' },
  info: {
    flex:          1,
    paddingTop:    14,
    paddingLeft:   8,
    paddingRight:  12,
    paddingBottom: 52,                        // space for 3 icon buttons
    justifyContent: 'flex-start',
  },
  category: { fontSize: 10, color: colors.textOnDarkSub, marginBottom: 3 },
  name:     { fontSize: 15, fontWeight: '800', color: colors.white, lineHeight: 20, marginBottom: 5 },
  price:    { fontSize: 16, fontWeight: '900', color: colors.primaryLight },

  // 3 icon circle buttons — mint, bottom-right
  actions: {
    position: 'absolute',
    bottom:   12,
    right:    12,
    flexDirection: 'row',
  },
  iconBtn: {
    width:           26,
    height:          26,
    borderRadius:    13,
    backgroundColor: colors.primaryLight,
    alignItems:      'center',
    justifyContent:  'center',
    marginLeft:      7,
  },
});

// ─── Section styles ───────────────────────────────────────────────────────────

const sec = StyleSheet.create({
  wrap: {
    marginTop:         spacing.lg,
    paddingHorizontal: H_PAD,
  },
  header: {
    flexDirection:  'row',
    justifyContent: 'space-between',
    alignItems:     'center',
    marginBottom:   8,
  },
  left: {
    flexDirection: 'row',
    alignItems:    'center',
  },
  bar: {
    width:        4,
    height:       28,
    borderRadius: 4,
    marginRight:  10,
  },
  titleRow: {
    flexDirection: 'row',
    alignItems:    'center',
  },
  label: {
    fontSize:      fontSize.xl,
    fontWeight:    '800',
    color:         colors.text,
    letterSpacing: -0.2,
    marginLeft:    6,
  },
  sub: {
    fontSize:   10,
    color:      colors.textMuted,
    marginTop:  1,
    marginLeft: 22,
  },
  seeAll: { fontSize: 12, fontWeight: '600' },
  divider: {
    height:       1.5,
    borderRadius: 2,
    opacity:      0.3,
    marginBottom: spacing.sm,
  },
  scroll: {
    paddingVertical: spacing.sm,
    paddingRight:    H_PAD,
  },
});
