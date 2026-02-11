import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  ScrollView,
  TouchableOpacity,
  StyleSheet,
  RefreshControl,
  Image,
  Dimensions,
  FlatList,
  Animated,
} from 'react-native';
import Ionicons from '@expo/vector-icons/Ionicons';
import { useNavigation } from '@react-navigation/native';
import { getFeaturedProducts, getCategories } from '../api';
import { mediaUrl } from '../api';
import ProductCard from '../components/ProductCard';
import ProductCardSmall from '../components/ProductCardSmall';
import { colors, spacing, fontSize } from '../theme';

const { width: SCREEN_WIDTH } = Dimensions.get('window');
const HERO_SLIDE_WIDTH = SCREEN_WIDTH - 32; // minus marginHorizontal*2

const CATS_PER_PAGE = 8; // 4 per row × 2 rows

const HERO_SLIDES = [
  { id: '1', badge: 'Hot Promotions', icon: 'flame', title: 'Fashion Trending', accent: 'Great Collection', desc: 'Save more with coupons & up to 20% off', img: 'https://via.placeholder.com/400x280/dbeafe/1e40af?text=Slide+1' },
  { id: '2', badge: 'New Arrivals', icon: 'star', title: 'Summer Style', accent: 'Fresh Picks', desc: 'Discover the latest trends for the season', img: 'https://via.placeholder.com/400x280/fce7f3/be185d?text=Slide+2' },
  { id: '3', badge: 'Best Sellers', icon: 'trending-up', title: 'Shop Smart', accent: 'Top Rated', desc: 'Handpicked favorites loved by customers', img: 'https://via.placeholder.com/400x280/d1fae5/047857?text=Slide+3' },
  { id: '4', badge: 'Limited Time', icon: 'time', title: 'Flash Sale', accent: 'Hurry Up', desc: 'Up to 40% off on selected items', img: 'https://via.placeholder.com/400x280/fef3c7/d97706?text=Slide+4' },
];

export default function HomeScreen({ onCartUpdate }) {
  const navigation = useNavigation();
  const [featured, setFeatured] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [catPage, setCatPage] = useState(0);
  const [heroIndex, setHeroIndex] = useState(0);
  const heroRef = useRef(null);
  const heroScrollX = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    const t = setInterval(() => {
      setHeroIndex((i) => {
        const next = (i + 1) % HERO_SLIDES.length;
        heroRef.current?.scrollToOffset({ offset: next * HERO_SLIDE_WIDTH, animated: true });
        return next;
      });
    }, 4000);
    return () => clearInterval(t);
  }, []);

  const onHeroScroll = Animated.event(
    [{ nativeEvent: { contentOffset: { x: heroScrollX } } }],
    { useNativeDriver: false }
  );

  const onHeroMomentumScrollEnd = (e) => {
    const i = Math.round(e.nativeEvent.contentOffset.x / HERO_SLIDE_WIDTH);
    setHeroIndex(Math.min(i, HERO_SLIDES.length - 1));
  };

  const load = async () => {
    try {
      const [featData, catData] = await Promise.all([
        getFeaturedProducts(),
        getCategories(),
      ]);
      setFeatured(Array.isArray(featData) ? featData : []);
      setCategories(Array.isArray(catData) ? catData : []);
    } catch (_) {
      setFeatured([]);
      setCategories([]);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => { load(); }, []);

  const onRefresh = () => { setRefreshing(true); load(); };

  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={styles.content}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} colors={[colors.primary]} />
      }
      showsVerticalScrollIndicator={false}
    >
      {/* Hero carousel - 4 animated slides */}
      <View style={styles.heroWrapper}>
        <FlatList
          ref={heroRef}
          data={HERO_SLIDES}
          keyExtractor={(item) => item.id}
          horizontal
          pagingEnabled
          showsHorizontalScrollIndicator={false}
          onScroll={onHeroScroll}
          onMomentumScrollEnd={onHeroMomentumScrollEnd}
          scrollEventThrottle={16}
          bounces={false}
          decelerationRate="fast"
          renderItem={({ item }) => (
            <View style={[styles.hero, { width: HERO_SLIDE_WIDTH }]}>
              <View style={styles.heroBadge}>
                <Ionicons name={item.icon} size={14} color={colors.primary} />
                <Text style={styles.heroBadgeText}>{item.badge}</Text>
              </View>
              <View style={styles.heroMain}>
                <View style={styles.heroContent}>
                  <Text style={styles.heroTitle}>
                    {item.title}{'\n'}
                    <Text style={styles.heroTitleAccent}>{item.accent}</Text>
                  </Text>
                  <Text style={styles.heroDesc}>{item.desc}</Text>
                  <TouchableOpacity
                    style={styles.heroBtn}
                    onPress={() => navigation.navigate('Shop')}
                    activeOpacity={0.85}
                  >
                    <Text style={styles.heroBtnText}>Shop Now</Text>
                    <Ionicons name="arrow-forward" size={18} color="#fff" style={{ marginLeft: 8 }} />
                  </TouchableOpacity>
                </View>
                <View style={styles.heroImageWrap}>
                  <View style={styles.heroImageInner}>
                    <Image source={{ uri: item.img }} style={styles.heroImage} resizeMode="cover" />
                  </View>
                </View>
              </View>
            </View>
          )}
        />
        <View style={styles.heroDots}>
          {HERO_SLIDES.map((_, i) => (
            <View
              key={i}
              style={[
                styles.heroDot,
                heroIndex === i && styles.heroDotActive,
              ]}
            />
          ))}
        </View>
      </View>

      {/* Popular Categories - 4 per row, 2 rows, arrows */}
      <View style={styles.section}>
        <View style={styles.sectionHeader}>
          <Text style={styles.sectionTitle}>
            <Text style={styles.sectionTitleAccent}>Popular</Text> Categories
          </Text>
          {categories.length > CATS_PER_PAGE && (
            <View style={styles.catArrows}>
              <TouchableOpacity
                style={[styles.catArrow, catPage <= 0 && styles.catArrowDisabled]}
                onPress={() => setCatPage((p) => Math.max(0, p - 1))}
                disabled={catPage <= 0}
              >
                <Ionicons name="chevron-back" size={22} color={catPage <= 0 ? colors.textMuted : colors.primary} />
              </TouchableOpacity>
              <TouchableOpacity
                style={[styles.catArrow, catPage >= Math.ceil(categories.length / CATS_PER_PAGE) - 1 && styles.catArrowDisabled]}
                onPress={() => setCatPage((p) => Math.min(Math.ceil(categories.length / CATS_PER_PAGE) - 1, p + 1))}
                disabled={catPage >= Math.ceil(categories.length / CATS_PER_PAGE) - 1}
              >
                <Ionicons name="chevron-forward" size={22} color={catPage >= Math.ceil(categories.length / CATS_PER_PAGE) - 1 ? colors.textMuted : colors.primary} />
              </TouchableOpacity>
            </View>
          )}
        </View>
        <View style={styles.catGrid}>
          {[0, 1].map((row) => (
            <View key={row} style={styles.catRow}>
              {[0, 1, 2, 3].map((col) => {
                const idx = catPage * CATS_PER_PAGE + row * 4 + col;
                const cat = categories[idx];
                if (!cat) return <View key={`e-${row}-${col}`} style={styles.catSlot} />;
                return (
                  <TouchableOpacity
                    key={cat.id}
                    style={styles.catSlot}
                    onPress={() => navigation.navigate('Shop', { category: cat.slug })}
                    activeOpacity={0.85}
                  >
                    <Image
                      source={{
                        uri: cat.cat_image ? mediaUrl(cat.cat_image) : 'https://via.placeholder.com/120x120',
                      }}
                      style={styles.categoryImage}
                      resizeMode="cover"
                    />
                    <Text style={styles.categoryName} numberOfLines={2}>{cat.category_name}</Text>
                  </TouchableOpacity>
                );
              })}
            </View>
          ))}
        </View>
      </View>

      {/* Featured Products - 2 per row like Shop */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>
          <Text style={styles.sectionTitleAccent}>Featured</Text> Products
        </Text>
        {loading ? (
          <Text style={styles.muted}>Loading...</Text>
        ) : featured.length === 0 ? (
          <View style={styles.emptyState}>
            <Text style={styles.muted}>No products yet</Text>
            <Text style={styles.hint}>Make sure Django is running and products exist in the store.</Text>
          </View>
        ) : (
          <View style={styles.featuredGrid}>
            {(() => {
              const rows = [];
              for (let i = 0; i < featured.length; i += 2) {
                rows.push(featured.slice(i, i + 2));
              }
              return rows.map((row, ri) => (
                <View key={ri} style={styles.featuredRow}>
                  {row.map((p, ci) => (
                    <View key={p.id} style={[styles.cardWrap, row.length === 1 && ci === 0 && styles.cardWrapHalf]}>
                      <ProductCard product={p} onCartUpdate={onCartUpdate} />
                    </View>
                  ))}
                  {row.length === 1 && <View style={styles.cardWrap} />}
                </View>
              ));
            })()}
          </View>
        )}
      </View>

      {/* New Arrivals - horizontal strip */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>
          <Text style={styles.sectionTitleAccent}>New</Text> Arrivals
        </Text>
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={styles.newArrivalsScroll}
          nestedScrollEnabled
        >
          {(featured.length ? featured : []).map((p) => (
            <ProductCardSmall key={p.id} product={p} onCartUpdate={onCartUpdate} />
          ))}
        </ScrollView>
      </View>

      {/* View all */}
      <TouchableOpacity
        style={styles.viewAllBtn}
        onPress={() => navigation.navigate('Shop')}
        activeOpacity={0.85}
      >
        <Text style={styles.viewAllBtnText}>View all products</Text>
      </TouchableOpacity>

      <View style={styles.bottomPad} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  content: { paddingTop: 0, paddingBottom: spacing.xl },
  heroWrapper: {
    marginTop: 0,
    marginHorizontal: spacing.md,
    marginBottom: spacing.sm,
    borderRadius: 24,
    overflow: 'hidden',
    shadowColor: colors.primary,
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.12,
    shadowRadius: 24,
    elevation: 8,
  },
  hero: {
    paddingTop: spacing.lg,
    paddingHorizontal: spacing.lg,
    paddingBottom: spacing.xl + 20,
    backgroundColor: colors.primaryLight,
    minHeight: 220,
  },
  heroDots: {
    position: 'absolute',
    bottom: spacing.md,
    left: 0,
    right: 0,
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
  },
  heroDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: 'rgba(255,255,255,0.6)',
    marginHorizontal: 4,
  },
  heroDotActive: {
    width: 24,
    backgroundColor: colors.primary,
  },
  heroBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',
    backgroundColor: 'rgba(255,255,255,0.9)',
    paddingHorizontal: spacing.md,
    paddingVertical: 6,
    borderRadius: 20,
    marginBottom: spacing.md,
    borderWidth: 1,
    borderColor: 'rgba(1,121,111,0.15)',
  },
  heroBadgeText: {
    fontSize: 12,
    fontWeight: '700',
    color: colors.primary,
    marginLeft: 6,
    letterSpacing: 0.3,
  },
  heroMain: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  heroContent: { flex: 1, paddingRight: spacing.md },
  heroTitle: {
    fontSize: 24,
    fontWeight: '800',
    color: colors.text,
    lineHeight: 32,
    marginBottom: 8,
    letterSpacing: -0.5,
  },
  heroTitleAccent: { color: colors.primary },
  heroDesc: {
    fontSize: fontSize.md,
    color: colors.textMuted,
    marginBottom: spacing.lg,
    lineHeight: 22,
  },
  heroBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',
    backgroundColor: colors.primary,
    paddingVertical: spacing.sm + 2,
    paddingHorizontal: spacing.lg + 4,
    borderRadius: 12,
    shadowColor: colors.primary,
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 4,
  },
  heroBtnText: { color: '#fff', fontWeight: '700', fontSize: fontSize.md },
  heroImageWrap: {
    width: SCREEN_WIDTH * 0.36,
    height: 120,
  },
  heroImageInner: {
    width: '100%',
    height: '100%',
    borderRadius: 20,
    overflow: 'hidden',
    backgroundColor: 'rgba(255,255,255,0.6)',
    borderWidth: 2,
    borderColor: 'rgba(255,255,255,0.8)',
  },
  heroImage: { width: '100%', height: '100%' },

  section: { marginTop: spacing.lg, paddingHorizontal: spacing.md },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: spacing.md,
  },
  sectionTitle: {
    fontSize: fontSize.xl,
    fontWeight: '700',
    color: colors.text,
    marginBottom: spacing.md,
  },
  sectionTitleAccent: { color: colors.primary },
  catArrows: { flexDirection: 'row', alignItems: 'center' },
  catArrow: {
    width: 36,
    height: 36,
    borderRadius: 18,
    borderWidth: 1,
    borderColor: colors.primary,
    backgroundColor: colors.primaryLight,
    alignItems: 'center',
    justifyContent: 'center',
    marginLeft: spacing.sm,
  },
  catArrowDisabled: {
    borderColor: colors.border,
    backgroundColor: colors.background,
  },
  catGrid: { marginBottom: 4 },
  catRow: { flexDirection: 'row', marginBottom: spacing.sm },
  catSlot: {
    flex: 1,
    alignItems: 'center',
    paddingHorizontal: 4,
  },
  categoryImage: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: colors.border,
    marginBottom: spacing.xs,
  },
  categoryName: {
    fontSize: 11,
    fontWeight: '600',
    color: colors.text,
    textAlign: 'center',
  },

  featuredGrid: { marginTop: spacing.xs },
  featuredRow: { flexDirection: 'row', marginBottom: spacing.md, paddingHorizontal: spacing.sm },
  cardWrap: { flex: 1, marginHorizontal: 4 },
  cardWrapHalf: { flexBasis: '50%', flexGrow: 0 },
  emptyState: { paddingVertical: spacing.lg },
  muted: { color: colors.textMuted, paddingVertical: spacing.sm, textAlign: 'center' },
  hint: { color: colors.textMuted, fontSize: fontSize.sm, paddingVertical: spacing.sm, fontStyle: 'italic', textAlign: 'center' },

  newArrivalsScroll: { paddingRight: spacing.md, paddingVertical: spacing.sm },
  viewAllBtn: {
    marginTop: spacing.lg,
    marginHorizontal: spacing.md,
    backgroundColor: colors.primary,
    paddingVertical: spacing.md,
    borderRadius: 12,
    alignItems: 'center',
  },
  viewAllBtnText: { color: '#fff', fontWeight: '700', fontSize: fontSize.lg },
  bottomPad: { height: spacing.xl },
});
