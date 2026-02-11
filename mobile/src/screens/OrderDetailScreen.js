import React, { useState, useEffect } from 'react';
import { View, Text, ScrollView, StyleSheet } from 'react-native';
import { useRoute } from '@react-navigation/native';
import { getOrder } from '../api';
import { colors, spacing, fontSize } from '../theme';

export default function OrderDetailScreen() {
  const route = useRoute();
  const id = route.params?.id;
  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    getOrder(id)
      .then(setOrder)
      .catch(() => setOrder(null))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <View style={styles.centered}><Text style={styles.muted}>Loading...</Text></View>;
  if (!order) return <View style={styles.centered}><Text style={styles.muted}>Order not found.</Text></View>;

  const items = order.order_products || order.orderproduct_set || order.items || [];

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>Order #{order.order_number}</Text>
      <Text style={styles.status}>Status: {order.status}</Text>
      <Text style={styles.total}>Total: ${Number(order.order_total || 0).toFixed(2)}</Text>
      {items.length > 0 && (
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Items</Text>
          {items.map((item) => (
            <View key={item.id} style={styles.row}>
              <Text style={styles.itemName}>{item.product_name || item.product?.product_name || 'Product'} </Text>
              <Text style={styles.itemQty}>×{item.quantity} — ${Number(item.product_price || 0).toFixed(2)}</Text>
            </View>
          ))}
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  content: { padding: spacing.lg },
  centered: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  muted: { color: colors.textMuted },
  title: { fontSize: fontSize.title, fontWeight: '700', color: colors.text, marginBottom: 4 },
  status: { fontSize: fontSize.md, color: colors.textMuted, marginBottom: 4 },
  total: { fontSize: fontSize.lg, fontWeight: '600', color: colors.primary, marginBottom: spacing.lg },
  section: { marginTop: spacing.md },
  sectionTitle: { fontSize: fontSize.lg, fontWeight: '600', marginBottom: spacing.sm },
  row: { flexDirection: 'row', justifyContent: 'space-between', paddingVertical: spacing.sm, borderBottomWidth: 1, borderBottomColor: colors.border },
  itemName: { flex: 1, fontSize: fontSize.md },
  itemQty: { fontSize: fontSize.sm, color: colors.textMuted },
});
