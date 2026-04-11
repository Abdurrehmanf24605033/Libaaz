import React from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
  ActivityIndicator,
  TouchableOpacity,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useNavigation, useRoute } from '@react-navigation/native';
import { MotiView } from 'moti';
import { COLORS, FONTFAMILY } from '../sellify-theme';
import { SellifyIcon } from '../sellify-components/SellifyIcon';
import OrderItemCard from '../sellify-components/OrderItemCard';
import { useGetOrderQuery } from '../store/services/libaazApi';

const STATUS_COLORS = {
  New: { bg: '#EFF6FF', text: '#3B82F6', icon: 'Clock' },
  Accepted: { bg: '#F0FDF4', text: '#22C55E', icon: 'CheckCircle' },
  Completed: { bg: '#F0FDF4', text: '#16A34A', icon: 'CheckCircle2' },
  Delivered: { bg: '#F0FDF4', text: '#166534', icon: 'PackageCheck' },
  Cancelled: { bg: '#FEF2F2', text: '#DC2626', icon: 'XCircle' },
};

export default function SellifyOrderDetailScreen() {
  const navigation = useNavigation();
  const route = useRoute();
  const { id, email } = route.params || {};

  const { data: order, isLoading, isError } = useGetOrderQuery(
    { id, email },
    { skip: !id }
  );

  if (isLoading) {
    return (
      <SafeAreaView style={styles.ScreenContainer} edges={['left', 'right', 'bottom']}>
        <View style={styles.CenteredContainer}>
          <ActivityIndicator size="large" color={COLORS.primaryOrangeHex} />
        </View>
      </SafeAreaView>
    );
  }

  if (isError || !order) {
    return (
      <SafeAreaView style={styles.ScreenContainer} edges={['left', 'right', 'bottom']}>
        <View style={styles.CenteredContainer}>
          <Text style={styles.ErrorText}>Order not found.</Text>
          <TouchableOpacity style={styles.BackBtn} onPress={() => navigation.goBack()}>
            <Text style={styles.BackBtnText}>Go Back</Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  const statusStyle = STATUS_COLORS[order.status] || STATUS_COLORS['New'];
  const items = order.order_items || [];

  return (
    <SafeAreaView style={styles.ScreenContainer} edges={['left', 'right', 'bottom']}>
      <ScrollView showsVerticalScrollIndicator={false} contentContainerStyle={styles.ScrollContent}>

        {/* Header */}
        <View style={styles.HeaderRow}>
          <View>
            <Text style={styles.PageTitle}>Order #{order.order_number}</Text>
            <Text style={styles.OrderDate}>
              {order.created_at ? new Date(order.created_at).toLocaleDateString('en-US', {
                weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
              }) : ''}
            </Text>
          </View>
          <View style={[styles.StatusBadge, { backgroundColor: statusStyle.bg }]}>
            <SellifyIcon name={statusStyle.icon} color={statusStyle.text} size={14} />
            <Text style={[styles.StatusText, { color: statusStyle.text }]}>{order.status}</Text>
          </View>
        </View>

        {/* Delivery Address */}
        <MotiView
          from={{ opacity: 0, translateY: 10 }}
          animate={{ opacity: 1, translateY: 0 }}
          transition={{ type: 'spring', damping: 12 }}
          style={styles.InfoCard}>
          <View style={styles.InfoCardHeader}>
            <SellifyIcon name="MapPin" color={COLORS.primaryOrangeHex} size={18} />
            <Text style={styles.InfoCardTitle}>Delivery Address</Text>
          </View>
          <Text style={styles.InfoCardText}>{order.first_name} {order.last_name}</Text>
          <Text style={styles.InfoCardText}>{order.address_line_1}</Text>
          {order.address_line_2 ? <Text style={styles.InfoCardText}>{order.address_line_2}</Text> : null}
          <Text style={styles.InfoCardText}>{[order.city, order.state, order.country].filter(Boolean).join(', ')}</Text>
          <Text style={styles.InfoCardText}>{order.phone}</Text>
          <Text style={styles.InfoCardText}>{order.email}</Text>
        </MotiView>

        {/* Payment */}
        <MotiView
          from={{ opacity: 0, translateY: 10 }}
          animate={{ opacity: 1, translateY: 0 }}
          transition={{ type: 'spring', damping: 12, delay: 100 }}
          style={styles.InfoCard}>
          <View style={styles.InfoCardHeader}>
            <SellifyIcon name="CreditCard" color={COLORS.primaryOrangeHex} size={18} />
            <Text style={styles.InfoCardTitle}>Payment</Text>
          </View>
          <View style={styles.PaymentRow}>
            <Text style={styles.InfoCardText}>{order.payment_method || 'COD'}</Text>
            <View style={[styles.StatusBadge, { backgroundColor: '#F0FDF4' }]}>
              <Text style={{ fontFamily: FONTFAMILY.poppins_medium, fontSize: 12, color: '#22C55E' }}>
                {order.is_ordered ? 'Confirmed' : 'Pending'}
              </Text>
            </View>
          </View>
        </MotiView>

        {/* Order Items */}
        <Text style={styles.SectionTitle}>Items Ordered</Text>
        <View style={styles.ItemsContainer}>
          {items.map((item, index) => (
            <MotiView
              key={item.id || index}
              from={{ opacity: 0, translateY: 10 }}
              animate={{ opacity: 1, translateY: 0 }}
              transition={{ type: 'spring', damping: 12, delay: index * 80 }}>
              <OrderItemCard
                product_name={item.product?.product_name || item.product_name || 'Product'}
                product_price={item.product_price}
                quantity={item.quantity}
                image={item.product?.images || ''}
                variations={item.variations || []}
              />
            </MotiView>
          ))}
        </View>

        {/* Totals */}
        <View style={styles.TotalsBox}>
          <View style={styles.TotalsRow}>
            <Text style={styles.TotalsLabel}>Tax</Text>
            <Text style={styles.TotalsValue}>${Number(order.tax || 0).toFixed(2)}</Text>
          </View>
          {order.discount_amount > 0 && (
            <View style={styles.TotalsRow}>
              <Text style={styles.TotalsLabel}>Discount</Text>
              <Text style={[styles.TotalsValue, { color: '#22C55E' }]}>
                -${Number(order.discount_amount).toFixed(2)}
              </Text>
            </View>
          )}
          <View style={[styles.TotalsRow, styles.TotalsRowLast]}>
            <Text style={styles.TotalsLabelBold}>Total</Text>
            <Text style={styles.TotalsValueBold}>${Number(order.order_total || 0).toFixed(2)}</Text>
          </View>
        </View>

        {/* Tracking */}
        {order.tracking_number && (
          <View style={styles.TrackingBox}>
            <SellifyIcon name="Truck" color={COLORS.primaryOrangeHex} size={18} />
            <Text style={styles.TrackingText}>Tracking: {order.tracking_number}</Text>
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  ScreenContainer: {
    flex: 1,
    backgroundColor: COLORS.primaryVeryWhiteHex,
  },
  ScrollContent: {
    padding: 20,
    gap: 16,
  },
  CenteredContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    gap: 12,
  },
  ErrorText: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 16,
    color: COLORS.primaryLightGreyHex,
  },
  BackBtn: {
    backgroundColor: COLORS.primaryOrangeHex,
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 12,
  },
  BackBtnText: {
    color: COLORS.primaryVeryWhiteHex,
    fontFamily: FONTFAMILY.poppins_semibold,
  },
  HeaderRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 8,
  },
  PageTitle: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 20,
    color: COLORS.primaryBlackHex,
  },
  OrderDate: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 12,
    color: COLORS.secondaryLightGreyHex,
    marginTop: 4,
  },
  StatusBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 20,
  },
  StatusText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 12,
  },
  InfoCard: {
    backgroundColor: COLORS.primaryWhiteHex,
    borderRadius: 16,
    padding: 16,
    gap: 4,
    borderWidth: 1,
    borderColor: '#E5E7EB',
  },
  InfoCardHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 8,
  },
  InfoCardTitle: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 15,
    color: COLORS.primaryBlackHex,
  },
  InfoCardText: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 13,
    color: COLORS.primaryLightGreyHex,
  },
  PaymentRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  SectionTitle: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 16,
    color: COLORS.primaryBlackHex,
    marginTop: 8,
  },
  ItemsContainer: {
    gap: 12,
  },
  TotalsBox: {
    backgroundColor: COLORS.primaryWhiteHex,
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
    borderColor: '#E5E7EB',
    gap: 6,
  },
  TotalsRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  TotalsRowLast: {
    borderTopWidth: 1,
    borderTopColor: '#E5E7EB',
    marginTop: 6,
    paddingTop: 10,
  },
  TotalsLabel: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 14,
    color: COLORS.primaryLightGreyHex,
  },
  TotalsValue: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 14,
    color: COLORS.primaryBlackHex,
  },
  TotalsLabelBold: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 16,
    color: COLORS.primaryBlackHex,
  },
  TotalsValueBold: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: COLORS.primaryOrangeHex,
  },
  TrackingBox: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: '#FFF7ED',
    padding: 14,
    borderRadius: 12,
  },
  TrackingText: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 13,
    color: COLORS.primaryOrangeHex,
  },
});
