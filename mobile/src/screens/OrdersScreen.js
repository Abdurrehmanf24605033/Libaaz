import React, { useState, useEffect } from 'react';
import { View, Text, FlatList, TouchableOpacity, StyleSheet } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { getMyOrders } from '../api';
import { colors, spacing, fontSize } from '../theme';

export default function OrdersScreen() {
  const navigation = useNavigation();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getMyOrders()
      .then((data) => setOrders(Array.isArray(data) ? data : []))
      .catch(() => setOrders([]))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <View style={styles.centered}><Text style={styles.muted}>Loading...</Text></View>;
  if (orders.length === 0) return <View style={styles.centered}><Text style={styles.muted}>No orders yet.</Text></View>;

  return (
    <View style={styles.container}>
      <FlatList
        data={orders}
        keyExtractor={(item) => String(item.id)}
        contentContainerStyle={styles.list}
        renderItem={({ item }) => (
          <TouchableOpacity style={styles.card} onPress={() => navigation.navigate('OrderDetail', { id: item.id })}>
            <Text style={styles.orderId}>Order #{item.order_number}</Text>
            <Text style={styles.amount}>${Number(item.order_total || 0).toFixed(2)}</Text>
            <Text style={styles.status}>{item.status}</Text>
          </TouchableOpacity>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  list: { padding: spacing.md },
  centered: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  muted: { color: colors.textMuted },
  card: { padding: spacing.md, backgroundColor: colors.cardBg, borderRadius: 8, marginBottom: spacing.md, borderWidth: 1, borderColor: colors.border },
  orderId: { fontSize: fontSize.lg, fontWeight: '600', color: colors.text },
  amount: { fontSize: fontSize.md, color: colors.primary, marginTop: 4 },
  status: { fontSize: fontSize.sm, color: colors.textMuted, marginTop: 4 },
});
