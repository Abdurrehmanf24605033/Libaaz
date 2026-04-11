import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  View,
  Text,
  ScrollView,
  TouchableOpacity,
  StyleSheet,
  RefreshControl,
  Image,
  Dimensions,
  Animated,
  FlatList,
  TextInput,
} from 'react-native';
import Ionicons from '@expo/vector-icons/Ionicons';
import { useNavigation } from '@react-navigation/native';
import {
  getFeaturedProducts,
  getCategories,
  getShowcaseSections,
  getHomeReviews,
  mediaUrl,
} from '../api';
import ProductCard from '../components/ProductCard';
import ShowcaseSections from '../components/ShowcaseSections';
import { colors, spacing, fontSize } from '../theme';

const { width: SW } = Dimensions.get('window');

const CATS_PER_PAGE     = 8;
const PRODUCTS_PER_PAGE = 6;

// ── Hero dimensions ──────────────────────────────────────────────────────────
const CARD_W    = 155;
const CARD_H    = 250;
const CARD_SLOT = Math.round(SW * 0.52);   // snap interval

// Dark header height = search bar (~56) + card top-half + some padding
const DARK_H = 56 + CARD_H / 2 + 32;      // dark area height above the card midpoint

// ─────────────────────────────────────────────────────────────────────────────
// HeroSlider
// The FlatList renders inside the FULL-height hero wrapper.
// scale + opacity from Animated.interpolate give the coverflow feel.
// ─────────────────────────────────────────────────────────────────────────────
function HeroSlider({ products, scrollX, flatRef }) {
  const sidePad = (SW - CARD_W) / 2;

  return (
    <FlatList
      ref={flatRef}
      data={products}
      keyExtractor={p => String(p.id)}
      horizontal
      pagingEnabled={false}
      snapToInterval={CARD_SLOT}
      snapToAlignment="center"
      decelerationRate="fast"
      showsHorizontalScrollIndicator={false}
      contentContainerStyle={{ paddingHorizontal: sidePad }}
      onScroll={Animated.event(
        [{ nativeEvent: { contentOffset: { x: scrollX } } }],
        { useNativeDriver: true },
      )}
      scrollEventThrottle={16}
      renderItem={({ item, index }) => {
        const range  = [(index - 1) * CARD_SLOT, index * CARD_SLOT, (index + 1) * CARD_SLOT];
        const scale  = scrollX.interpolate({ inputRange: range, outputRange: [0.82, 1, 0.82], extrapolate: 'clamp' });
        const opc    = scrollX.interpolate({ inputRange: range, outputRange: [0.65, 1, 0.65], extrapolate: 'clamp' });
        const imgUri = item?.images ? mediaUrl(item.images) : null;
        const price  = Number(item?.price) || 0;
        const name   = item?.product_name || '';

        return (
          <Animated.View style={{ width: CARD_W, marginHorizontal: (CARD_SLOT - CARD_W) / 2, transform: [{ scale }], opacity: opc }}>
            <View style={hs.card}>
              {/* TOP — mint image area */}
              <View style={hs.imgArea}>
                <Image
                  source={{ uri: imgUri || 'https://via.placeholder.com/300x300' }}
                  style={hs.img}
                  resizeMode="cover"
                />
              </View>
              {/* BOTTOM — dark info area */}
              <View style={hs.infoArea}>
                <Text style={hs.name} numberOfLines={1}>{name}</Text>
                <View style={hs.row}>
                  <Text style={hs.price}>${price}</Text>
                  <View style={hs.addBtn}>
                    <Ionicons name="add" size={20} color={colors.white} />
                  </View>
                </View>
              </View>
            </View>
          </Animated.View>
        );
      }}
    />
  );
}

// ─────────────────────────────────────────────────────────────────────────────
// HomeScreen
// ─────────────────────────────────────────────────────────────────────────────
export default function HomeScreen({ onCartUpdate }) {
  const navigation = useNavigation();

  const [featured,    setFeatured]    = useState([]);
  const [categories,  setCategories]  = useState([]);
  const [showcase,    setShowcase]    = useState([]);
  const [reviews,     setReviews]     = useState([]);
  const [loading,     setLoading]     = useState(true);
  const [refreshing,  setRefreshing]  = useState(false);
  const [catPage,     setCatPage]     = useState(0);
  const [productPage, setProductPage] = useState(0);
  const [activeDot,   setActiveDot]   = useState(0);

  const scrollX = useRef(new Animated.Value(0)).current;
  const flatRef = useRef(null);
  const heroIdx = useRef(0);
  const autoRef = useRef(null);

  const heroProducts = featured.slice(0, 5);

  const scrollToIdx = useCallback(idx => {
    heroIdx.current = idx;
    flatRef.current?.scrollToOffset({ offset: idx * CARD_SLOT, animated: true });
  }, []);

  const startAuto = useCallback(() => {
    clearInterval(autoRef.current);
    autoRef.current = setInterval(() => {
      const next = (heroIdx.current + 1) % Math.max(1, heroProducts.length);
      scrollToIdx(next);
    }, 3000);
  }, [heroProducts.length, scrollToIdx]);

  useEffect(() => {
    if (heroProducts.length > 1) startAuto();
    return () => clearInterval(autoRef.current);
  }, [heroProducts.length, startAuto]);

  useEffect(() => {
    const id = scrollX.addListener(({ value }) => {
      const idx = Math.round(value / CARD_SLOT);
      setActiveDot(Math.max(0, Math.min(idx, heroProducts.length - 1)));
    });
    return () => scrollX.removeListener(id);
  }, [scrollX, heroProducts.length]);

  const load = async () => {
    try {
      const [featData, catData, showData, rvData] = await Promise.all([
        getFeaturedProducts(), getCategories(), getShowcaseSections(), getHomeReviews(),
      ]);
      setFeatured(Array.isArray(featData)  ? featData  : []);
      setCategories(Array.isArray(catData) ? catData   : []);
      setShowcase(Array.isArray(showData)  ? showData  : []);
      setReviews(Array.isArray(rvData)     ? rvData    : []);
    } catch (_) {
      setFeatured([]); setCategories([]); setShowcase([]); setReviews([]);
    } finally {
      setLoading(false); setRefreshing(false);
    }
  };

  useEffect(() => { load(); }, []);
  const onRefresh = () => { setRefreshing(true); load(); };

  const allSections = [
    ...(featured.length > 0 ? [{ id: 'new_arrivals', label: 'New Arrivals', icon: 'sparkles-outline', accent: colors.primary, products: featured }] : []),
    ...showcase,
  ];

  // Total hero block height = dark area + bottom half of card + dots
  const HERO_TOTAL = DARK_H + CARD_H / 2 + 36;

  return (
    <ScrollView
      style={s.scroll}
      contentContainerStyle={s.content}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={colors.primaryLight} colors={[colors.primaryMid]} />}
      showsVerticalScrollIndicator={false}
    >

      {/* ══════════════════════════════════════════════════════════
          HERO BLOCK
          Structure (top to bottom):
          ┌────────────────────────────────────────┐  ← top of dark bg
          │  search bar                            │
          │  ┌──────────────────────────────────┐  │
          │  │   top half of card (dark bg)     │  │
          ├──┴──────────────────────────────────┴──┤  ← dark/light boundary (oval curve)
          │     bottom half of card (light bg)     │
          │     dots                               │
          └────────────────────────────────────────┘
          We achieve this by:
          1. Putting the dark bg (DARK_H tall) + card top-half inside a View.
          2. Absolutely positioning the FlatList so it straddles the boundary.
          3. Giving the entire hero block height = DARK_H + CARD_H/2 + dot area.
      ══════════════════════════════════════════════════════════ */}
      <View style={{ height: HERO_TOTAL }}>

        {/* Dark background layer with deep oval bottom */}
        <View style={[s.darkBg, { height: DARK_H }]} />

        {/* Search bar — sits on dark bg */}
        <View style={[s.searchRow, { position: 'absolute', top: spacing.md, left: 0, right: 0 }]}>
          <View style={s.searchBox}>
            <Ionicons name="search-outline" size={14} color="rgba(255,255,255,0.6)" />
            <TextInput
              placeholder="Search products…"
              placeholderTextColor="rgba(255,255,255,0.45)"
              style={s.searchInput}
              returnKeyType="search"
              onSubmitEditing={({ nativeEvent }) =>
                navigation.navigate('Shop', { search: nativeEvent.text })
              }
            />
          </View>
        </View>

        {/* Hero FlatList — absolutely positioned so top edge is at (DARK_H - CARD_H/2),
            meaning the card midpoint aligns exactly with the dark/light boundary */}
        <View
          style={{
            position: 'absolute',
            top: DARK_H - CARD_H / 2,
            left: 0,
            right: 0,
            height: CARD_H,
            zIndex: 10,
          }}
        >
          {heroProducts.length > 0 ? (
            <HeroSlider products={heroProducts} scrollX={scrollX} flatRef={flatRef} />
          ) : (
            <View style={s.heroPlaceholder}>
              <Text style={s.heroPlaceholderTxt}>Loading…</Text>
            </View>
          )}
        </View>

        {/* Dots — in the light area, below the card bottom edge */}
        {heroProducts.length > 1 && (
          <View
            style={[
              s.dotsRow,
              { position: 'absolute', bottom: 4, left: 0, right: 0 },
            ]}
          >
            {heroProducts.map((_, i) => (
              <TouchableOpacity
                key={i}
                onPress={() => { clearInterval(autoRef.current); scrollToIdx(i); startAuto(); }}
                activeOpacity={0.8}
                hitSlop={{ top: 10, bottom: 10, left: 8, right: 8 }}
              >
                <View style={[s.dot, i === activeDot && s.dotActive]} />
              </TouchableOpacity>
            ))}
          </View>
        )}
      </View>

      {/* ══════════════════════════════════════════
          POPULAR CATEGORIES
      ══════════════════════════════════════════ */}
      <View style={s.section}>
        <View style={s.secHeader}>
          <Text style={s.secTitle}><Text style={s.accent}>Popular</Text> Categories</Text>
          {categories.length > CATS_PER_PAGE && (
            <View style={s.rowFlex}>
              <TouchableOpacity
                style={[s.catArrow, catPage <= 0 && s.catArrowOff]}
                onPress={() => setCatPage(p => Math.max(0, p - 1))}
                disabled={catPage <= 0}
              >
                <Ionicons name="chevron-back" size={18} color={catPage <= 0 ? colors.border : colors.primary} />
              </TouchableOpacity>
              <TouchableOpacity
                style={[s.catArrow, catPage >= Math.ceil(categories.length / CATS_PER_PAGE) - 1 && s.catArrowOff]}
                onPress={() => setCatPage(p => Math.min(Math.ceil(categories.length / CATS_PER_PAGE) - 1, p + 1))}
                disabled={catPage >= Math.ceil(categories.length / CATS_PER_PAGE) - 1}
              >
                <Ionicons name="chevron-forward" size={18} color={catPage >= Math.ceil(categories.length / CATS_PER_PAGE) - 1 ? colors.border : colors.primary} />
              </TouchableOpacity>
            </View>
          )}
        </View>
        <View style={s.catGrid}>
          {[0, 1].map(row => (
            <View key={row} style={s.catRow}>
              {[0, 1, 2, 3].map(col => {
                const idx = catPage * CATS_PER_PAGE + row * 4 + col;
                const cat = categories[idx];
                if (!cat) return <View key={`e${row}${col}`} style={s.catSlot} />;
                return (
                  <TouchableOpacity key={cat.id} style={s.catSlot} onPress={() => navigation.navigate('Shop', { category: cat.slug })} activeOpacity={0.85}>
                    <View style={s.catImgWrap}>
                      <Image source={{ uri: cat.cat_image ? mediaUrl(cat.cat_image) : 'https://via.placeholder.com/120' }} style={s.catImg} resizeMode="cover" />
                    </View>
                    <Text style={s.catName} numberOfLines={2}>{cat.category_name}</Text>
                  </TouchableOpacity>
                );
              })}
            </View>
          ))}
        </View>
      </View>

      {/* ══════════════════════════════════════════
          SHOWCASE SECTIONS
      ══════════════════════════════════════════ */}
      <ShowcaseSections sections={allSections} onCartUpdate={onCartUpdate} />

      {/* ══════════════════════════════════════════
          FEATURED PRODUCTS + PAGINATOR
      ══════════════════════════════════════════ */}
      <View style={s.section}>
        <Text style={s.secTitle}><Text style={s.accent}>Featured</Text> Products</Text>

        {loading ? (
          <Text style={s.muted}>Loading…</Text>
        ) : featured.length === 0 ? (
          <Text style={s.muted}>No products yet</Text>
        ) : (() => {
          const totalPages = Math.ceil(featured.length / PRODUCTS_PER_PAGE);
          const paginated  = featured.slice(productPage * PRODUCTS_PER_PAGE, (productPage + 1) * PRODUCTS_PER_PAGE);
          const rows = [];
          for (let i = 0; i < paginated.length; i += 2) rows.push(paginated.slice(i, i + 2));

          let pgStart = Math.max(0, productPage - 2);
          let pgEnd   = Math.min(totalPages - 1, productPage + 2);
          if (pgEnd - pgStart < 4) {
            if (pgStart === 0) pgEnd = Math.min(totalPages - 1, 4);
            else pgStart = Math.max(0, pgEnd - 4);
          }
          const pageNums = [];
          for (let i = pgStart; i <= pgEnd; i++) pageNums.push(i);

          return (
            <>
              <View style={s.featGrid}>
                {rows.map((row, ri) => (
                  <View key={ri} style={s.featRow}>
                    {row.map((p, ci) => (
                      <View key={p.id} style={[s.cardWrap, row.length === 1 && ci === 0 && s.cardWrapHalf]}>
                        <ProductCard product={p} onCartUpdate={onCartUpdate} />
                      </View>
                    ))}
                    {row.length === 1 && <View style={s.cardWrap} />}
                  </View>
                ))}
              </View>

              {totalPages > 1 && (
                <View style={s.pgBar}>
                  <TouchableOpacity style={[s.pgArrow, productPage === 0 && s.pgArrowOff]} onPress={() => setProductPage(p => Math.max(0, p - 1))} disabled={productPage === 0}>
                    <Ionicons name="chevron-back" size={13} color={productPage === 0 ? '#9ca3af' : colors.primary} />
                  </TouchableOpacity>
                  <View style={s.pgNums}>
                    {pageNums.map(n => (
                      <TouchableOpacity key={n} style={[s.pgNum, n === productPage && s.pgNumActive]} onPress={() => setProductPage(n)}>
                        <Text style={[s.pgNumTxt, n === productPage && s.pgNumTxtActive]}>{n + 1}</Text>
                      </TouchableOpacity>
                    ))}
                  </View>
                  <TouchableOpacity style={[s.pgArrow, productPage === totalPages - 1 && s.pgArrowOff]} onPress={() => setProductPage(p => Math.min(totalPages - 1, p + 1))} disabled={productPage === totalPages - 1}>
                    <Ionicons name="chevron-forward" size={13} color={productPage === totalPages - 1 ? '#9ca3af' : colors.primary} />
                  </TouchableOpacity>
                </View>
              )}
            </>
          );
        })()}
      </View>

      {/* ══════════════════════════════════════════
          ABOUT US
      ══════════════════════════════════════════ */}
      <View style={s.aboutBox}>
        <View style={s.aboutIcon}>
          <Ionicons name="storefront-outline" size={32} color={colors.primaryLight} />
        </View>
        <Text style={s.aboutTitle}>About Libaaz</Text>
        <Text style={s.aboutBody}>
          Libaaz is your one-stop fashion destination — curated styles, premium quality,
          and unbeatable prices delivered straight to your door.
        </Text>
        <View style={s.statsRow}>
          {[
            { icon: 'cube-outline',   val: '500+', lbl: 'Products'  },
            { icon: 'people-outline', val: '10k+', lbl: 'Customers' },
            { icon: 'star-outline',   val: '4.8',  lbl: 'Rating'    },
            { icon: 'rocket-outline', val: 'Free', lbl: 'Shipping'  },
          ].map(st => (
            <View key={st.lbl} style={s.statItem}>
              <View style={s.statIcon}><Ionicons name={st.icon} size={18} color={colors.primaryLight} /></View>
              <Text style={s.statVal}>{st.val}</Text>
              <Text style={s.statLbl}>{st.lbl}</Text>
            </View>
          ))}
        </View>
      </View>

      {/* ══════════════════════════════════════════
          CUSTOMER REVIEWS
      ══════════════════════════════════════════ */}
      {reviews.length > 0 && (
        <View style={s.rvWrap}>
          <Text style={[s.secTitle, { paddingHorizontal: spacing.md, marginBottom: spacing.md }]}>
            <Text style={s.accent}>Customer</Text> Reviews
          </Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={s.rvScroll} nestedScrollEnabled>
            {reviews.map(rv => {
              const full = Math.floor(rv.rating || 0);
              const half = (rv.rating - full) >= 0.5 ? 1 : 0;
              const empty = 5 - full - half;
              return (
                <View key={rv.id} style={s.rvCard}>
                  <View style={s.rvStars}>
                    {[...Array(full)].map((_,i)  => <Ionicons key={`f${i}`} name="star"         size={12} color={colors.star}   />)}
                    {half ? <Ionicons key="h"      name="star-half"           size={12} color={colors.star}   /> : null}
                    {[...Array(empty)].map((_,i)  => <Ionicons key={`e${i}`} name="star-outline" size={12} color={colors.border} />)}
                  </View>
                  {rv.subject ? <Text style={s.rvSubject} numberOfLines={1}>{rv.subject}</Text> : null}
                  <Text style={s.rvText} numberOfLines={4}>{rv.review}</Text>
                  <View style={s.rvFooter}>
                    <View style={s.rvAvatar}>
                      <Text style={s.rvAvatarTxt}>{(rv.user_name || 'U').charAt(0).toUpperCase()}</Text>
                    </View>
                    <View style={{ flex: 1 }}>
                      <Text style={s.rvName}>{rv.user_name || 'Customer'}</Text>
                      <Text style={s.rvProduct} numberOfLines={1}>{rv.product?.product_name || ''}</Text>
                    </View>
                  </View>
                </View>
              );
            })}
          </ScrollView>
        </View>
      )}

      {/* View All */}
      <TouchableOpacity style={s.viewAllBtn} onPress={() => navigation.navigate('Shop')} activeOpacity={0.85}>
        <Text style={s.viewAllTxt}>View All Products</Text>
        <Ionicons name="arrow-forward" size={16} color={colors.primaryLight} style={{ marginLeft: 6 }} />
      </TouchableOpacity>

      <View style={{ height: spacing.xl * 2 }} />
    </ScrollView>
  );
}

// ─── Hero card styles ─────────────────────────────────────────────────────────
const hs = StyleSheet.create({
  card: {
    width: CARD_W, height: CARD_H, borderRadius: 22, overflow: 'hidden',
    shadowColor: '#000', shadowOffset: { width: 0, height: 10 },
    shadowOpacity: 0.28, shadowRadius: 16, elevation: 14,
  },
  imgArea: { height: CARD_H * 0.60, backgroundColor: colors.primaryLight },
  img:     { width: '100%', height: '100%' },
  infoArea: {
    flex: 1, backgroundColor: colors.primary,
    paddingHorizontal: 14, paddingVertical: 10, justifyContent: 'space-between',
  },
  name:   { fontSize: 13, fontWeight: '800', color: colors.white },
  row:    { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  price:  { fontSize: 16, fontWeight: '900', color: colors.primaryLight },
  addBtn: { width: 32, height: 32, borderRadius: 10, backgroundColor: colors.primaryMid, alignItems: 'center', justifyContent: 'center' },
});

// ─── Screen styles ────────────────────────────────────────────────────────────
const s = StyleSheet.create({
  scroll:  { flex: 1, backgroundColor: colors.pageBg },
  content: { paddingTop: 0 },

  // ── Dark background shape ────────────────────────────────
  // Fills the top portion; deep rounded bottom gives the oval curve.
  // No overflow needed — the FlatList is absolutely positioned OVER it.
  darkBg: {
    position: 'absolute',
    top: 0, left: 0, right: 0,
    backgroundColor: colors.primary,
    borderBottomLeftRadius:  70,
    borderBottomRightRadius: 70,
  },

  // ── Search ────────────────────────────────────────────────
  searchRow: { paddingHorizontal: spacing.md },
  searchBox: {
    flexDirection: 'row', alignItems: 'center',
    backgroundColor: 'rgba(255,255,255,0.13)',
    borderRadius: 26, paddingHorizontal: spacing.md, paddingVertical: 10,
    borderWidth: 1, borderColor: 'rgba(255,255,255,0.18)',
  },
  searchInput: { flex: 1, color: colors.white, fontSize: fontSize.md, padding: 0, marginLeft: 8 },
  heroPlaceholder:    { height: CARD_H, justifyContent: 'center', alignItems: 'center' },
  heroPlaceholderTxt: { color: 'rgba(255,255,255,0.4)', fontSize: 13 },

  // ── Dots ──────────────────────────────────────────────────
  dotsRow: { flexDirection: 'row', justifyContent: 'center', alignItems: 'center' },
  dot:      { width: 7, height: 7, borderRadius: 4, backgroundColor: 'rgba(13,46,34,0.25)', marginHorizontal: 3 },
  dotActive: { width: 22, backgroundColor: colors.primaryMid },

  // ── Sections ──────────────────────────────────────────────
  section: { marginTop: spacing.lg, paddingHorizontal: spacing.md },
  secHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: spacing.md },
  secTitle: { fontSize: fontSize.xl, fontWeight: '700', color: colors.text },
  accent:   { color: colors.primaryMid },
  muted:    { color: colors.textMuted, paddingVertical: spacing.sm, textAlign: 'center' },
  rowFlex:  { flexDirection: 'row', alignItems: 'center' },

  // ── Categories ────────────────────────────────────────────
  catArrow: {
    width: 32, height: 32, borderRadius: 16,
    borderWidth: 1, borderColor: colors.primaryMid, backgroundColor: colors.primaryLight,
    alignItems: 'center', justifyContent: 'center', marginLeft: spacing.sm,
  },
  catArrowOff: { borderColor: colors.border, backgroundColor: colors.pageBg },
  catGrid:  { marginBottom: 4 },
  catRow:   { flexDirection: 'row', marginBottom: spacing.sm },
  catSlot:  { flex: 1, alignItems: 'center', paddingHorizontal: 4 },
  catImgWrap: {
    width: 60, height: 60, borderRadius: 30,
    backgroundColor: colors.primaryLight, overflow: 'hidden',
    marginBottom: spacing.xs, borderWidth: 2, borderColor: colors.border,
  },
  catImg:  { width: '100%', height: '100%' },
  catName: { fontSize: 10, fontWeight: '600', color: colors.text, textAlign: 'center' },

  // ── Featured grid ─────────────────────────────────────────
  featGrid: { marginTop: spacing.xs },
  featRow:  { flexDirection: 'row', marginBottom: spacing.md, paddingHorizontal: spacing.sm },
  cardWrap:     { flex: 1, marginHorizontal: 4 },
  cardWrapHalf: { flexBasis: '50%', flexGrow: 0 },

  // ── Paginator ─────────────────────────────────────────────
  pgBar: {
    flexDirection: 'row', alignItems: 'center', justifyContent: 'center',
    paddingTop: spacing.md, paddingBottom: spacing.sm,
    borderTopWidth: 1, borderTopColor: colors.border, marginTop: spacing.sm,
  },
  pgArrow: {
    width: 30, height: 30, borderRadius: 8,
    borderWidth: 1, borderColor: colors.primaryMid, backgroundColor: colors.primaryLight,
    alignItems: 'center', justifyContent: 'center', marginHorizontal: 2,
  },
  pgArrowOff:    { borderColor: colors.border, backgroundColor: colors.pageBg },
  pgNums:        { flexDirection: 'row', alignItems: 'center', marginHorizontal: 4 },
  pgNum: {
    minWidth: 30, height: 30, borderRadius: 8,
    borderWidth: 1, borderColor: colors.border, backgroundColor: colors.pageBg,
    alignItems: 'center', justifyContent: 'center', paddingHorizontal: 4, marginHorizontal: 2,
  },
  pgNumActive:    { borderColor: colors.primaryMid, backgroundColor: colors.primaryLight },
  pgNumTxt:       { fontSize: fontSize.sm, fontWeight: '600', color: colors.textMuted },
  pgNumTxtActive: { color: colors.primaryMid },

  // ── About ────────────────────────────────────────────────
  aboutBox: {
    marginTop: spacing.xl, marginHorizontal: spacing.md,
    backgroundColor: colors.primary, borderRadius: 24,
    padding: spacing.lg, alignItems: 'center',
  },
  aboutIcon: {
    width: 64, height: 64, borderRadius: 32,
    backgroundColor: 'rgba(255,255,255,0.10)',
    alignItems: 'center', justifyContent: 'center', marginBottom: spacing.md,
  },
  aboutTitle: { fontSize: fontSize.title, fontWeight: '800', color: colors.white, marginBottom: spacing.sm },
  aboutBody:  { fontSize: fontSize.md, color: 'rgba(255,255,255,0.70)', textAlign: 'center', lineHeight: 22, marginBottom: spacing.lg },
  statsRow:  { flexDirection: 'row', justifyContent: 'space-between', width: '100%' },
  statItem:  { alignItems: 'center', flex: 1 },
  statIcon:  { width: 40, height: 40, borderRadius: 20, backgroundColor: 'rgba(255,255,255,0.12)', alignItems: 'center', justifyContent: 'center', marginBottom: 5 },
  statVal:   { fontSize: 15, fontWeight: '800', color: colors.primaryLight, marginBottom: 2 },
  statLbl:   { fontSize: 10, color: 'rgba(255,255,255,0.60)', fontWeight: '500' },

  // ── Reviews ───────────────────────────────────────────────
  rvWrap:    { marginTop: spacing.xl },
  rvScroll:  { paddingVertical: spacing.sm, paddingRight: spacing.md, paddingLeft: spacing.md },
  rvCard: {
    width: 240, backgroundColor: colors.white, borderRadius: 20,
    padding: spacing.md, borderWidth: 1.5, borderColor: colors.primaryLight,
    marginRight: spacing.md,
    shadowColor: colors.primary, shadowOffset: { width: 0, height: 3 },
    shadowOpacity: 0.08, shadowRadius: 8, elevation: 3,
  },
  rvStars:     { flexDirection: 'row', marginBottom: 6 },
  rvSubject:   { fontSize: fontSize.sm, fontWeight: '700', color: colors.text, marginBottom: 4 },
  rvText:      { fontSize: 12, color: colors.textMuted, lineHeight: 18, marginBottom: spacing.md },
  rvFooter:    { flexDirection: 'row', alignItems: 'center' },
  rvAvatar:    { width: 34, height: 34, borderRadius: 17, backgroundColor: colors.primaryLight, alignItems: 'center', justifyContent: 'center', marginRight: 10 },
  rvAvatarTxt: { fontSize: 15, fontWeight: '800', color: colors.primaryMid },
  rvName:      { fontSize: 12, fontWeight: '700', color: colors.text },
  rvProduct:   { fontSize: 10, color: colors.textMuted },

  // ── View all ──────────────────────────────────────────────
  viewAllBtn: {
    marginTop: spacing.xl, marginHorizontal: spacing.md,
    backgroundColor: colors.primary, paddingVertical: spacing.md,
    borderRadius: 14, alignItems: 'center', flexDirection: 'row', justifyContent: 'center',
  },
  viewAllTxt: { color: colors.primaryLight, fontWeight: '700', fontSize: fontSize.lg },
});
