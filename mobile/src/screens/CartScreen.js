import React, { useState, useEffect } from 'react';
import { View, Text, ScrollView, Image, TouchableOpacity, StyleSheet, Alert } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { getCart, updateCartItem, removeCartItem, mediaUrl } from '../api';
import { colors, spacing, fontSize } from '../theme';

export default function CartScreen({ onCartUpdate }) {
  const navigation = useNavigation();
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [count, setCount] = useState(0);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    try {
      const data = await getCart();
      setItems(data?.items || []);
      setTotal(Number(data?.total) || 0);
      setCount(Number(data?.count) || 0);
      if (onCartUpdate) onCartUpdate();
    } catch (_) {
      setItems([]);
      setTotal(0);
      setCount(0);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const updateQty = async (itemId, newQty) => {
    if (newQty < 1) return;
    try {
      await updateCartItem(itemId, newQty);
      load();
    } catch (_) {}
  };

  const remove = async (itemId) => {
    try {
      await removeCartItem(itemId);
      load();
    } catch (_) {}
  };

  if (loading) return <View style={styles.centered}><Text style={styles.muted}>Loading...</Text></View>;

  if (items.length === 0) {
    return (
      <View style={styles.centered}>
        <Text style={styles.muted}>Your cart is empty.</Text>
        <TouchableOpacity style={styles.btn} onPress={() => navigation.navigate('Shop')}>
          <Text style={styles.btnText}>Browse Shop</Text>
        </TouchableOpacity>
      </View>
    );
  }

  const subtotal = items.reduce((sum, it) => sum + Number(it.product?.price || 0) * (it.quantity || 0), 0);
  const tax = Math.round(subtotal * 0.02 * 100) / 100;
  const grandTotal = Math.round((subtotal + tax) * 100) / 100;

  return (
    <View style={styles.container}>
      <ScrollView style={styles.scroll} contentContainerStyle={styles.content}>
        <Text style={styles.cartTitle}>Cart</Text>
        {items.map((item) => {
          const price = Number(item.product?.price || 0);
          const qty = item.quantity || 0;
          const itemSubtotal = (price * qty).toFixed(2);
          return (
            <View key={item.id} style={styles.row}>
              <Image
                source={{ uri: item.product?.images ? mediaUrl(item.product.images) : 'https://via.placeholder.com/80' }}
                style={styles.thumb}
              />
              <View style={styles.info}>
                <Text style={styles.name} numberOfLines={2}>{item.product?.product_name}</Text>
                <Text style={styles.price}>${price.toFixed(2)}</Text>
                <View style={styles.actions}>
                  <View style={styles.qtyWrap}>
                    <TouchableOpacity onPress={() => updateQty(item.id, item.quantity - 1)} style={styles.qtyBtn}>
                      <Text style={styles.qtyBtnText}>−</Text>
                    </TouchableOpacity>
                    <Text style={styles.qtyText}>{qty}</Text>
                    <TouchableOpacity onPress={() => updateQty(item.id, item.quantity + 1)} style={styles.qtyBtn}>
                      <Text style={styles.qtyBtnText}>+</Text>
                    </TouchableOpacity>
                  </View>
                  <TouchableOpacity onPress={() => remove(item.id)} style={styles.removeBtn}>
                    <Text style={styles.removeText}>Remove</Text>
                  </TouchableOpacity>
                </View>
                <Text style={styles.subtotalRow}>Subtotal: ${itemSubtotal}</Text>
              </View>
            </View>
          );
        })}
        <View style={styles.totalsBox}>
          <Text style={styles.totalsTitle}>Cart totals</Text>
          <View style={styles.totalsRow}>
            <Text style={styles.totalsLabel}>Subtotal</Text>
            <Text style={styles.totalsValue}>${subtotal.toFixed(2)}</Text>
          </View>
          <View style={styles.totalsRow}>
            <Text style={styles.totalsLabel}>Tax (2%)</Text>
            <Text style={styles.totalsValue}>${tax.toFixed(2)}</Text>
          </View>
          <View style={[styles.totalsRow, styles.totalsRowLast]}>
            <Text style={styles.totalsLabelBold}>Total</Text>
            <Text style={styles.totalsValueBold}>${grandTotal.toFixed(2)}</Text>
          </View>
        </View>
      </ScrollView>
      <View style={styles.footer}>
        <TouchableOpacity style={styles.checkoutBtn} onPress={() => navigation.navigate('Checkout')}>
          <Text style={styles.checkoutBtnText}>Proceed to checkout</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.continueBtn} onPress={() => navigation.navigate('Shop')}>
          <Text style={styles.continueBtnText}>Continue shopping</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  scroll: { flex: 1 },
  content: { padding: spacing.md, paddingBottom: 120 },
  cartTitle: { fontSize: fontSize.title, fontWeight: '700', color: colors.primary, marginBottom: spacing.md },
  centered: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: spacing.lg },
  muted: { color: colors.textMuted, marginBottom: spacing.md },
  btn: { backgroundColor: colors.primary, paddingVertical: spacing.md, paddingHorizontal: spacing.lg, borderRadius: 8 },
  btnText: { color: '#fff', fontWeight: '600' },
  row: { flexDirection: 'row', paddingVertical: spacing.md, borderBottomWidth: 1, borderBottomColor: colors.border },
  thumb: { width: 64, height: 64, borderRadius: 8, marginRight: spacing.md },
  info: { flex: 1 },
  name: { fontSize: fontSize.lg, fontWeight: '600', color: colors.text, marginBottom: 4 },
  price: { fontSize: fontSize.sm, color: colors.primary, fontWeight: '600', marginBottom: 4 },
  actions: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 4 },
  qtyWrap: { flexDirection: 'row', alignItems: 'center' },
  qtyBtn: { width: 28, height: 28, borderRadius: 14, backgroundColor: colors.primaryLight, borderWidth: 1, borderColor: colors.primary, alignItems: 'center', justifyContent: 'center' },
  qtyBtnText: { fontSize: 16, fontWeight: '600', color: colors.primary },
  qtyText: { marginHorizontal: spacing.sm, fontSize: fontSize.md, minWidth: 24, textAlign: 'center' },
  removeBtn: {},
  removeText: { color: colors.danger, fontSize: fontSize.sm },
  subtotalRow: { fontSize: fontSize.sm, color: colors.textMuted },
  totalsBox: { marginTop: spacing.lg, padding: spacing.md, backgroundColor: colors.cardBg, borderRadius: 12, borderWidth: 1, borderColor: colors.border },
  totalsTitle: { fontSize: fontSize.lg, fontWeight: '700', color: colors.text, marginBottom: spacing.sm },
  totalsRow: { flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 4 },
  totalsRowLast: { borderTopWidth: 1, borderTopColor: colors.border, marginTop: 4, paddingTop: spacing.sm },
  totalsLabel: { fontSize: fontSize.md, color: colors.text },
  totalsValue: { fontSize: fontSize.md, color: colors.primary, fontWeight: '600' },
  totalsLabelBold: { fontSize: fontSize.lg, fontWeight: '700', color: colors.text },
  totalsValueBold: { fontSize: fontSize.lg, fontWeight: '700', color: colors.primary },
  footer: { position: 'absolute', bottom: 0, left: 0, right: 0, padding: spacing.md, backgroundColor: colors.background, borderTopWidth: 1, borderTopColor: colors.border },
  checkoutBtn: { backgroundColor: colors.primary, paddingVertical: spacing.md, borderRadius: 8, alignItems: 'center', marginBottom: spacing.sm },
  checkoutBtnText: { color: '#fff', fontWeight: '600', fontSize: fontSize.lg },
  continueBtn: { paddingVertical: spacing.sm, alignItems: 'center', borderWidth: 1, borderColor: colors.primary, borderRadius: 8 },
  continueBtnText: { color: colors.primary, fontWeight: '600', fontSize: fontSize.md },
});
