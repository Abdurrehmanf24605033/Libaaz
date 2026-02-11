import React, { useState, useEffect, useRef } from 'react';
import { View, Text, ScrollView, TextInput, TouchableOpacity, StyleSheet, FlatList, RefreshControl, Animated, Dimensions, Pressable } from 'react-native';
import { useRoute } from '@react-navigation/native';
import Ionicons from '@expo/vector-icons/Ionicons';
import { getProducts, getCategories } from '../api';
import ProductCard from '../components/ProductCard';
import { colors, spacing, fontSize } from '../theme';

export default function ShopScreen({ onCartUpdate }) {
  const route = useRoute();
  const initialCategory = route.params?.category ?? '';
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState(initialCategory);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [error, setError] = useState(null);
  const [filterOpen, setFilterOpen] = useState(false);
  const [minPrice, setMinPrice] = useState('');
  const [maxPrice, setMaxPrice] = useState('');
  const [filterCategory, setFilterCategory] = useState('');
  const [filterMinPrice, setFilterMinPrice] = useState('');
  const [filterMaxPrice, setFilterMaxPrice] = useState('');
  const filterSlideAnim = useRef(new Animated.Value(-Dimensions.get('window').width * 0.8)).current;
  const overlayOpacity = useRef(new Animated.Value(0)).current;

  useEffect(() => { setCategory(route.params?.category ?? ''); }, [route.params?.category]);

  const openFilter = () => {
    setFilterCategory(category);
    setFilterMinPrice(minPrice);
    setFilterMaxPrice(maxPrice);
    setFilterOpen(true);
    Animated.parallel([
      Animated.spring(filterSlideAnim, { toValue: 0, useNativeDriver: true, tension: 65, friction: 11 }),
      Animated.timing(overlayOpacity, { toValue: 1, duration: 250, useNativeDriver: true }),
    ]).start();
  };

  const closeFilter = () => {
    Animated.parallel([
      Animated.timing(filterSlideAnim, { toValue: -Dimensions.get('window').width * 0.8, duration: 220, useNativeDriver: true }),
      Animated.timing(overlayOpacity, { toValue: 0, duration: 200, useNativeDriver: true }),
    ]).start(() => setFilterOpen(false));
  };

  const applyFilters = () => {
    setCategory(filterCategory);
    setMinPrice(filterMinPrice);
    setMaxPrice(filterMaxPrice);
    setPage(1);
    closeFilter();
  };

  const clearFilters = () => {
    setCategory('');
    setMinPrice('');
    setMaxPrice('');
    setFilterCategory('');
    setFilterMinPrice('');
    setFilterMaxPrice('');
    setPage(1);
    closeFilter();
  };

  const loadCategories = async () => {
    try {
      const data = await getCategories();
      setCategories(Array.isArray(data) ? data : []);
    } catch (_) {
      setCategories([]);
    }
  };

  const loadProducts = async (p = 1, append = false) => {
    try {
      if (!append) { setLoading(true); setError(null); }
      const data = await getProducts({
        page: p,
        page_size: 12,
        search: search || undefined,
        category: category || undefined,
        min_price: minPrice ? String(minPrice).replace(/\D/g, '') : undefined,
        max_price: maxPrice ? String(maxPrice).replace(/\D/g, '') : undefined,
      });
      const list = data?.results || [];
      setProducts(append ? (prev) => [...prev, ...list] : list);
      setTotalPages(data?.total_pages || 1);
      setTotalCount(data?.count || 0);
    } catch (err) {
      if (!append) setProducts([]);
      const msg = err?.message || err?.response?.data?.detail || 'Network error';
      setError(String(msg));
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => { loadCategories(); }, []);
  useEffect(() => {
    setPage(1);
    loadProducts(1);
  }, [search, category, minPrice, maxPrice]);

  const onRefresh = () => { setRefreshing(true); setPage(1); loadProducts(1); };
  const goToPage = (p) => {
    if (p < 1 || p > totalPages || loading) return;
    setPage(p);
    loadProducts(p);
  };
  const pagesToShow = () => {
    const pages = [];
    const max = 5;
    let start = Math.max(1, page - 2);
    let end = Math.min(totalPages, start + max - 1);
    if (end - start + 1 < max) start = Math.max(1, end - max + 1);
    for (let i = start; i <= end; i++) pages.push(i);
    return pages;
  };

  return (
    <View style={styles.container}>
      <View style={styles.filters}>
        <TextInput
          style={styles.input}
          placeholder="Search..."
          value={search}
          onChangeText={setSearch}
          placeholderTextColor={colors.textMuted}
        />
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          style={styles.catScroll}
          contentContainerStyle={styles.catScrollContent}
          nestedScrollEnabled
        >
          <TouchableOpacity
            style={[styles.catChip, !category && styles.catChipActive]}
            onPress={() => setCategory('')}
          >
            <Text style={[styles.catChipText, !category && styles.catChipTextActive]}>All</Text>
          </TouchableOpacity>
          {categories.map((c) => (
            <TouchableOpacity
              key={c.id}
              style={[styles.catChip, category === c.slug && styles.catChipActive]}
              onPress={() => setCategory(c.slug)}
            >
              <Text style={[styles.catChipText, category === c.slug && styles.catChipTextActive]}>{c.category_name}</Text>
            </TouchableOpacity>
          ))}
        </ScrollView>
      </View>
      <View style={styles.countRow}>
        <TouchableOpacity style={styles.filterBtn} onPress={openFilter} activeOpacity={0.7}>
          <Ionicons name="filter" size={20} color={colors.primary} />
        </TouchableOpacity>
        <Text style={styles.count}>{totalCount} product(s)</Text>
      </View>
      {filterOpen && (
        <View style={styles.filterOverlayWrap} pointerEvents="box-none">
          <Pressable style={StyleSheet.absoluteFill} onPress={closeFilter}>
            <Animated.View style={[styles.overlay, { opacity: overlayOpacity }]} />
          </Pressable>
          <Animated.View style={[styles.filterPanel, { transform: [{ translateX: filterSlideAnim }] }]}>
            <View style={styles.filterHeader}>
              <Text style={styles.filterTitle}>Refine Selection</Text>
              <TouchableOpacity onPress={closeFilter} style={styles.filterClose}>
                <Ionicons name="close" size={24} color={colors.primary} />
              </TouchableOpacity>
            </View>
            <ScrollView style={styles.filterContent} showsVerticalScrollIndicator={false}>
              <Text style={styles.filterSectionTitle}>Categories</Text>
              <TouchableOpacity
                style={[styles.filterOption, !filterCategory && styles.filterOptionActive]}
                onPress={() => setFilterCategory('')}
              >
                <Text style={[styles.filterOptionText, !filterCategory && styles.filterOptionTextActive]}>All</Text>
              </TouchableOpacity>
              {categories.map((c) => (
                <TouchableOpacity
                  key={c.id}
                  style={[styles.filterOption, filterCategory === c.slug && styles.filterOptionActive]}
                  onPress={() => setFilterCategory(c.slug)}
                >
                  <Text style={[styles.filterOptionText, filterCategory === c.slug && styles.filterOptionTextActive]}>{c.category_name}</Text>
                </TouchableOpacity>
              ))}
              <Text style={[styles.filterSectionTitle, { marginTop: spacing.lg }]}>Price Range</Text>
              <View style={styles.priceRow}>
                <TextInput
                  style={styles.priceInput}
                  placeholder="Min $"
                  placeholderTextColor={colors.textMuted}
                  value={filterMinPrice}
                  onChangeText={setFilterMinPrice}
                  keyboardType="numeric"
                />
                <Text style={styles.priceDash}>–</Text>
                <TextInput
                  style={styles.priceInput}
                  placeholder="Max $"
                  placeholderTextColor={colors.textMuted}
                  value={filterMaxPrice}
                  onChangeText={setFilterMaxPrice}
                  keyboardType="numeric"
                />
              </View>
            </ScrollView>
            <View style={styles.filterActions}>
              <TouchableOpacity style={styles.clearBtn} onPress={clearFilters}>
                <Ionicons name="close-circle-outline" size={18} color={colors.textMuted} />
                <Text style={styles.clearBtnText}>Clear</Text>
              </TouchableOpacity>
              <TouchableOpacity style={styles.applyBtn} onPress={applyFilters}>
                <Ionicons name="checkmark" size={18} color="#fff" />
                <Text style={styles.applyBtnText}>Apply</Text>
              </TouchableOpacity>
            </View>
          </Animated.View>
        </View>
      )}
      <FlatList
        data={products}
        keyExtractor={(item) => String(item.id)}
        numColumns={2}
        columnWrapperStyle={styles.row}
        renderItem={({ item, index }) => {
          const isLastAlone = products.length % 2 === 1 && index === products.length - 1;
          return (
            <View style={[styles.cardWrap, isLastAlone && styles.cardWrapHalf]}>
              <ProductCard product={item} onCartUpdate={onCartUpdate} />
            </View>
          );
        }}
        contentContainerStyle={styles.list}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} colors={[colors.primary]} />}
        ListFooterComponent={
          totalPages > 1 && products.length > 0 ? (
            <View style={styles.paginator}>
              <TouchableOpacity
                style={[styles.paginatorArrow, page <= 1 && styles.paginatorArrowDisabled, { marginRight: spacing.sm }]}
                onPress={() => goToPage(page - 1)}
                disabled={page <= 1}
              >
                <Ionicons name="chevron-back" size={20} color={page <= 1 ? colors.textMuted : colors.primary} />
              </TouchableOpacity>
              <View style={[styles.paginatorNumbers, { marginRight: spacing.sm }]}>
                {pagesToShow().map((p) => (
                  <TouchableOpacity
                    key={p}
                    style={[styles.paginatorNum, p === page && styles.paginatorNumActive]}
                    onPress={() => goToPage(p)}
                  >
                    <Text style={[styles.paginatorNumText, p === page && styles.paginatorNumTextActive]}>{p}</Text>
                  </TouchableOpacity>
                ))}
              </View>
              <TouchableOpacity
                style={[styles.paginatorArrow, page >= totalPages && styles.paginatorArrowDisabled]}
                onPress={() => goToPage(page + 1)}
                disabled={page >= totalPages}
              >
                <Ionicons name="chevron-forward" size={20} color={page >= totalPages ? colors.textMuted : colors.primary} />
              </TouchableOpacity>
            </View>
          ) : null
        }
        ListEmptyComponent={
          loading ? <Text style={styles.muted}>Loading...</Text>
            : error ? (
              <View style={styles.errorWrap}>
                <Text style={styles.errorText}>Could not load products</Text>
                <Text style={styles.hint}>{error}</Text>
                <Text style={styles.hint}>Ensure Django is running: python manage.py runserver 0.0.0.0:8000</Text>
                <Text style={styles.hint}>On physical device: set API_HOST_OVERRIDE in mobile/src/config.js to your computer IP</Text>
              </View>
            ) : (
              <Text style={styles.muted}>No products.</Text>
            )
        }
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  filters: { padding: spacing.md, paddingBottom: 0 },
  input: {
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 8,
    padding: spacing.sm,
    marginBottom: spacing.sm,
    fontSize: fontSize.lg,
    color: colors.text,
  },
  catScroll: { marginBottom: spacing.sm, maxHeight: 44, flexGrow: 0 },
  catScrollContent: { paddingRight: spacing.lg, flexDirection: 'row', alignItems: 'center' },
  catChip: { marginRight: spacing.sm, paddingHorizontal: spacing.md, paddingVertical: spacing.sm, borderRadius: 20, backgroundColor: colors.primaryLight, borderWidth: 1.5, borderColor: colors.border },
  catChipActive: { backgroundColor: colors.primary, borderColor: colors.primary },
  catChipText: { fontSize: fontSize.md, color: colors.text },
  catChipTextActive: { color: '#fff', fontWeight: '600' },
  countRow: { flexDirection: 'row', alignItems: 'center', paddingHorizontal: spacing.md, marginBottom: spacing.sm },
  filterBtn: { marginRight: spacing.sm, padding: 4 },
  count: { fontSize: fontSize.sm, color: colors.textMuted },
  filterOverlayWrap: { position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, zIndex: 1000, elevation: 10 },
  overlay: { ...StyleSheet.absoluteFillObject, backgroundColor: 'rgba(0,0,0,0.4)' },
  filterPanel: {
    position: 'absolute',
    left: 0,
    top: 0,
    bottom: 0,
    width: Dimensions.get('window').width * 0.8,
    backgroundColor: colors.background,
    zIndex: 1001,
    elevation: 10,
    shadowColor: '#000',
    shadowOffset: { width: 2, height: 0 },
    shadowOpacity: 0.15,
    shadowRadius: 8,
  },
  filterHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: spacing.lg,
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },
  filterTitle: { fontSize: fontSize.xl, fontWeight: '600', color: colors.primary },
  filterClose: { padding: 4 },
  filterContent: { flex: 1, padding: spacing.lg },
  filterSectionTitle: { fontSize: fontSize.md, fontWeight: '600', color: colors.primary, marginBottom: spacing.sm },
  filterOption: {
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.md,
    marginBottom: 4,
    borderRadius: 8,
    backgroundColor: colors.primaryLight,
    borderWidth: 1,
    borderColor: colors.border,
  },
  filterOptionActive: { backgroundColor: colors.primaryLight, borderColor: colors.primary },
  filterOptionText: { fontSize: fontSize.md, color: colors.text },
  filterOptionTextActive: { color: colors.primary, fontWeight: '600' },
  priceRow: { flexDirection: 'row', alignItems: 'center', marginTop: spacing.xs },
  priceInput: {
    flex: 1,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 8,
    padding: spacing.sm,
    fontSize: fontSize.md,
    color: colors.text,
  },
  priceDash: { marginHorizontal: spacing.sm, color: colors.textMuted },
  filterActions: {
    flexDirection: 'row',
    padding: spacing.lg,
    borderTopWidth: 1,
    borderTopColor: colors.border,
  },
  clearBtn: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: spacing.sm,
    paddingVertical: spacing.md,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.background,
  },
  clearBtnText: { fontSize: fontSize.md, color: colors.textMuted, marginLeft: 6 },
  applyBtn: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: spacing.md,
    borderRadius: 8,
    backgroundColor: colors.primary,
  },
  applyBtnText: { fontSize: fontSize.md, fontWeight: '600', color: '#fff', marginLeft: 6 },
  row: { marginBottom: spacing.md, paddingHorizontal: spacing.sm, flexDirection: 'row' },
  cardWrap: { flex: 1, marginHorizontal: 4 },
  cardWrapHalf: { flexBasis: '50%', flexGrow: 0 },
  list: { padding: spacing.md, paddingBottom: spacing.xl },
  paginator: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: spacing.lg,
    marginTop: spacing.sm,
    borderTopWidth: 1,
    borderTopColor: colors.border,
  },
  paginatorArrow: {
    width: 36,
    height: 36,
    borderRadius: 18,
    borderWidth: 1,
    borderColor: colors.primary,
    backgroundColor: colors.primaryLight,
    alignItems: 'center',
    justifyContent: 'center',
  },
  paginatorArrowDisabled: {
    borderColor: colors.border,
    backgroundColor: colors.background,
  },
  paginatorNumbers: { flexDirection: 'row', alignItems: 'center' },
  paginatorNum: {
    minWidth: 36,
    height: 36,
    marginHorizontal: 2,
    borderRadius: 18,
    borderWidth: 1,
    borderColor: colors.border,
    alignItems: 'center',
    justifyContent: 'center',
  },
  paginatorNumActive: {
    borderColor: colors.primary,
    backgroundColor: colors.primaryLight,
  },
  paginatorNumText: { fontSize: 14, fontWeight: '500', color: colors.text },
  paginatorNumTextActive: { color: colors.primary, fontWeight: '600' },
  muted: { color: colors.textMuted, padding: spacing.lg, textAlign: 'center' },
  errorWrap: { padding: spacing.lg, alignItems: 'center' },
  errorText: { color: colors.danger, fontWeight: '600', marginBottom: spacing.sm },
  hint: { color: colors.textMuted, fontSize: fontSize.sm, textAlign: 'center', marginTop: 4 },
});
