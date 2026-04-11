import React, { useRef, useState } from 'react';
import {
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
  FlatList,
  Dimensions,
  ActivityIndicator,
  Image,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useNavigation } from '@react-navigation/native';
import { COLORS, FONTFAMILY } from '../sellify-theme';
import { SellifyIcon } from '../sellify-components/SellifyIcon';
import SellifyProductCard from '../sellify-components/SellifyProductCard';
import {
  useGetProductsQuery,
  useGetCategoriesQuery,
  useGetShowcaseSectionsQuery,
  useAddToCartMutation,
  useAddToWishlistMutation,
  mediaUrl,
} from '../store/services/libaazApi';
import { addToCompare } from '../api';

const { width: SW } = Dimensions.get('window');
const ORANGE = '#D17842';

// ── Static horizontal product row (manual scroll only) ────────────────────────
function AutoScrollRow({ products, onProductPress, onCartPress, onWishlistPress, onComparePress }) {
  if (!products || products.length === 0) return null;

  return (
    <FlatList
      data={products}
      horizontal
      showsHorizontalScrollIndicator={false}
      keyExtractor={item => String(item.id)}
      contentContainerStyle={{ paddingHorizontal: 16, gap: 14 }}
      renderItem={({ item }) => (
        <ShowcaseCard
          item={item}
          onPress={() => onProductPress(item)}
          onCart={() => onCartPress(item)}
          onWishlist={() => onWishlistPress(item)}
          onCompare={() => onComparePress(item)}
        />
      )}
    />
  );
}

// ── Single showcase card — matches website style, brown theme ─────────────────
function ShowcaseCard({ item, onPress, onCart, onWishlist, onCompare }) {
  const imageUri = mediaUrl(item.images);
  return (
    <TouchableOpacity onPress={onPress} activeOpacity={0.88}>
      <View style={sc.card}>
        {/* Left white strip + image */}
        <View style={sc.imageWrap}>
          <Image source={{ uri: imageUri }} style={sc.image} resizeMode="cover" />
        </View>
        {/* Right info panel */}
        <View style={sc.info}>
          <Text style={sc.category} numberOfLines={1}>
            {item.category?.category_name ?? ''}
          </Text>
          <Text style={sc.name} numberOfLines={2}>{item.product_name}</Text>
          <Text style={sc.price}>${item.price}</Text>
          <View style={sc.actions}>
            <TouchableOpacity style={sc.actionBtn} onPress={onCart}>
              <SellifyIcon name="ShoppingCart" size={15} color="#fff" />
            </TouchableOpacity>
            <TouchableOpacity style={[sc.actionBtn, sc.outlineBtn]} onPress={onWishlist}>
              <SellifyIcon name="Heart" size={15} color={ORANGE} />
            </TouchableOpacity>
            <TouchableOpacity style={[sc.actionBtn, sc.outlineBtn]} onPress={onCompare}>
              <SellifyIcon name="ArrowsLeftRight" size={15} color={ORANGE} />
            </TouchableOpacity>
          </View>
        </View>
      </View>
    </TouchableOpacity>
  );
}

const CARD_IMG_W = SW * 0.26;

const sc = StyleSheet.create({
  card: {
    width: SW * 0.88,
    backgroundColor: '#fff',
    borderRadius: 18,
    borderWidth: 1.5,
    borderColor: '#F0E8DF',
    shadowColor: '#000',
    shadowOpacity: 0.07,
    shadowRadius: 8,
    elevation: 3,
    flexDirection: 'row',
    overflow: 'hidden',
  },
  // White padding on all 4 sides of the image
  imageWrap: {
    padding: 10,
    backgroundColor: '#fff',
    justifyContent: 'center',
    alignItems: 'center',
  },
  image: {
    width: CARD_IMG_W,
    height: CARD_IMG_W * 1.3,
    borderRadius: 12,
    backgroundColor: '#F8F4F0',
  },
  info: {
    flex: 1,
    paddingVertical: 14,
    paddingRight: 12,
    paddingLeft: 10,
    justifyContent: 'space-between',
  },
  category: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 10,
    color: ORANGE,
    textTransform: 'uppercase',
    letterSpacing: 0.5,
  },
  name: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 14,
    color: '#0C0F14',
    marginTop: 3,
    marginBottom: 4,
  },
  price: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 15,
    color: ORANGE,
    marginBottom: 8,
  },
  actions: { flexDirection: 'row', gap: 7 },
  actionBtn: {
    backgroundColor: ORANGE,
    padding: 7,
    borderRadius: 9,
  },
  outlineBtn: {
    backgroundColor: '#FFF7ED',
    borderWidth: 1,
    borderColor: '#F0D9C8',
  },
});

// ── Section heading ────────────────────────────────────────────────────────────
function SectionHeading({ label }) {
  return (
    <Text style={h.label}>{label}</Text>
  );
}
const h = StyleSheet.create({
  label: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: ORANGE,
    paddingHorizontal: 16,
    marginBottom: 10,
  },
});

// ── Main home screen ──────────────────────────────────────────────────────────
export default function SellifyHomeScreen({ onCartUpdate, searchQuery = '' }) {
  const navigation = useNavigation();

  const { data: productsData, isLoading, isError, refetch } = useGetProductsQuery(
    { page_size: 100 },
    { refetchOnFocus: true, refetchOnMountOrArgChange: true }
  );
  const { data: categoriesData } = useGetCategoriesQuery();
  const { data: sections } = useGetShowcaseSectionsQuery();
  const [addToCart] = useAddToCartMutation();
  const [addToWishlist] = useAddToWishlistMutation();

  const allProducts = productsData?.results ?? (Array.isArray(productsData) ? productsData : []);
  const djangoCategories = categoriesData?.map(c => c.category_name) ?? [];
  const categories = ['All', ...djangoCategories];

  const [categoryIndex, setCategoryIndex] = useState({ index: 0, category: 'All' });
  const ListRef = useRef(null);

  // Apply both external search (from header) and category filter
  const filtered = allProducts
    .filter(item =>
      categoryIndex.category === 'All'
        ? true
        : (item.category?.category_name ?? '') === categoryIndex.category
    )
    .filter(item => {
      if (!searchQuery) return true;
      const q = searchQuery.toLowerCase();
      return item.product_name.toLowerCase().includes(q) ||
        (item.description ?? '').toLowerCase().includes(q);
    });

  // Get showcase sections from Django
  const hotSection = sections?.find(s => s.id === 'hot');
  const dealsSection = sections?.find(s => s.id === 'deals');
  const trendySection = sections?.find(s => s.id === 'trendy');

  const handleAddToCart = async (product) => {
    try {
      await addToCart({ product_id: product.id, quantity: 1 }).unwrap();
      if (onCartUpdate) onCartUpdate();
    } catch (_) {}
  };

  const handleWishlist = async (product) => {
    try {
      await addToWishlist(product.id).unwrap();
      if (onCartUpdate) onCartUpdate();
    } catch (_) {}
  };

  const handleCompare = async (product) => {
    try {
      await addToCompare(product.id);
      if (onCartUpdate) onCartUpdate();
    } catch (_) {}
  };

  const goToProduct = (product) => {
    navigation.navigate('ProductDetail', { id: product.id });
  };

  return (
    <SafeAreaView style={styles.screen}>
      <StatusBar barStyle="dark-content" backgroundColor="#fff" />
      <ScrollView
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
        contentContainerStyle={styles.scroll}>

        {/* ── Section 1: Hot Releases ── */}
        {hotSection && (
          <View style={styles.section}>
            <SectionHeading label="Hot Releases" />
            <AutoScrollRow
              products={hotSection.products}
              onProductPress={goToProduct}
              onCartPress={handleAddToCart}
              onWishlistPress={handleWishlist}
              onComparePress={handleCompare}
            />
          </View>
        )}

        {/* ── Section 2: Deals & Outlet ── */}
        {dealsSection && (
          <View style={styles.section}>
            <SectionHeading label="Deals & Outlet" />
            <AutoScrollRow
              products={dealsSection.products}
              onProductPress={goToProduct}
              onCartPress={handleAddToCart}
              onWishlistPress={handleWishlist}
              onComparePress={handleCompare}
            />
          </View>
        )}

        {/* ── Section 3: Trendy ── */}
        {trendySection && (
          <View style={styles.section}>
            <SectionHeading label="Trendy" />
            <AutoScrollRow
              products={trendySection.products}
              onProductPress={goToProduct}
              onCartPress={handleAddToCart}
              onWishlistPress={handleWishlist}
              onComparePress={handleCompare}
            />
          </View>
        )}

        {/* ── Divider ── */}
        <View style={styles.divider} />

        {/* ── Category pills ── */}
        <FlatList
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={styles.catList}
          data={categories}
          keyExtractor={(item, i) => String(i)}
          renderItem={({ index, item }) => (
            <TouchableOpacity
              style={styles.catWrap}
              onPress={() => {
                ListRef?.current?.scrollToOffset({ animated: true, offset: 0 });
                setCategoryIndex({ index, category: item });
              }}>
              <Text style={[styles.catText, categoryIndex.index === index && { color: ORANGE }]}>
                {item}
              </Text>
              {categoryIndex.index === index && <View style={styles.catDot} />}
            </TouchableOpacity>
          )}
        />

        {/* ── Product grid ── */}
        {isLoading ? (
          <View style={styles.center}>
            <ActivityIndicator size="large" color={ORANGE} />
          </View>
        ) : isError ? (
          <View style={styles.center}>
            <Text style={styles.catText}>Could not load products.</Text>
            <TouchableOpacity onPress={refetch} style={{ marginTop: 12 }}>
              <Text style={{ color: ORANGE, fontFamily: FONTFAMILY.poppins_semibold }}>Retry</Text>
            </TouchableOpacity>
          </View>
        ) : (
          <FlatList
            ref={ListRef}
            scrollEnabled={false}
            data={filtered}
            numColumns={2}
            contentContainerStyle={styles.grid}
            keyExtractor={item => String(item.id)}
            ListEmptyComponent={
              <View style={styles.center}>
                <Text style={styles.catText}>No Products Available</Text>
              </View>
            }
            renderItem={({ index, item }) => (
              <View style={{ marginRight: index % 2 === 0 ? 14 : 0, marginBottom: 14 }}>
                <SellifyProductCard
                  id={item.id}
                  image={item.images}
                  name={item.product_name}
                  brand={item.category?.category_name ?? ''}
                  average_rating={item.average_rating}
                  price={item.price}
                  onCardPress={() => goToProduct(item)}
                  onPlusPressed={() => handleAddToCart(item)}
                  onWishlistPressed={() => handleWishlist(item)}
                  onComparePressed={() => handleCompare(item)}
                />
              </View>
            )}
          />
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: '#F3F3F3' },
  scroll: { flexGrow: 1, paddingTop: 8 },
  section: { marginBottom: 20 },
  divider: {
    height: 1,
    backgroundColor: '#E8E8E8',
    marginHorizontal: 16,
    marginVertical: 12,
  },
  catList: { paddingHorizontal: 16, marginBottom: 14, gap: 4 },
  catWrap: { alignItems: 'center', paddingHorizontal: 12, paddingVertical: 4 },
  catText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 15,
    color: '#52555A',
    marginBottom: 2,
  },
  catDot: {
    width: 8, height: 8, borderRadius: 4, backgroundColor: ORANGE,
  },
  grid: { paddingHorizontal: 16, paddingBottom: 20 },
  center: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 40,
  },
});
