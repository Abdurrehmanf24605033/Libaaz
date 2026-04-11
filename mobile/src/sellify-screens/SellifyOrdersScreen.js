/**
 * My Orders screen.
 * - Authenticated users: orders fetched by user account.
 * - Guests: prompt for email, then look up orders by that email.
 */
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  FlatList,
  TouchableOpacity,
  StyleSheet,
  ActivityIndicator,
  TextInput,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useNavigation } from '@react-navigation/native';
import { MotiView } from 'moti';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useSelector } from 'react-redux';
import { COLORS, FONTFAMILY } from '../sellify-theme';
import { SellifyIcon } from '../sellify-components/SellifyIcon';
import { useGetMyOrdersQuery } from '../store/services/libaazApi';

const LAST_EMAIL_KEY = '@libaaz_last_order_email';

const STATUS_COLORS = {
  New:       { bg: '#EFF6FF', text: '#3B82F6' },
  Accepted:  { bg: '#F0FDF4', text: '#22C55E' },
  Completed: { bg: '#F0FDF4', text: '#16A34A' },
  Delivered: { bg: '#F0FDF4', text: '#166534' },
  Cancelled: { bg: '#FEF2F2', text: '#DC2626' },
};

export default function SellifyOrdersScreen() {
  const navigation = useNavigation();
  const auth = useSelector(state => state.auth);
  const isAuthenticated = auth?.isAuthenticated;

  const [guestEmail, setGuestEmail] = useState('');
  const [submittedEmail, setSubmittedEmail] = useState(null);

  // Load last used email from storage
  useEffect(() => {
    AsyncStorage.getItem(LAST_EMAIL_KEY).then(e => {
      if (e) setSubmittedEmail(e);
    });
  }, []);

  const queryArg = isAuthenticated
    ? undefined
    : (submittedEmail ? { email: submittedEmail } : null);

  const { data: orders, isLoading, isError, refetch } = useGetMyOrdersQuery(
    queryArg,
    { skip: !isAuthenticated && !submittedEmail, refetchOnFocus: true }
  );

  const handleEmailSubmit = async () => {
    const e = guestEmail.trim().toLowerCase();
    if (!e) return;
    await AsyncStorage.setItem(LAST_EMAIL_KEY, e);
    setSubmittedEmail(e);
  };

  // Guest email prompt
  if (!isAuthenticated && !submittedEmail) {
    return (
      <SafeAreaView style={styles.ScreenContainer} edges={['left', 'right', 'bottom']}>
        <View style={styles.CenteredContainer}>
          <SellifyIcon name="ShoppingBag" size={48} color={COLORS.secondaryLightGreyHex} />
          <Text style={styles.EmptyTitle}>Find Your Orders</Text>
          <Text style={styles.EmptySubText}>Enter the email you used when checking out</Text>
          <TextInput
            style={styles.EmailInput}
            placeholder="your@email.com"
            placeholderTextColor={COLORS.secondaryLightGreyHex}
            value={guestEmail}
            onChangeText={setGuestEmail}
            keyboardType="email-address"
            autoCapitalize="none"
          />
          <TouchableOpacity style={styles.RetryBtn} onPress={handleEmailSubmit}>
            <Text style={styles.RetryBtnText}>Look Up Orders</Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  if (isLoading) {
    return (
      <SafeAreaView style={styles.ScreenContainer} edges={['left', 'right', 'bottom']}>
        <View style={styles.CenteredContainer}>
          <ActivityIndicator size="large" color={COLORS.primaryOrangeHex} />
        </View>
      </SafeAreaView>
    );
  }

  if (isError) {
    return (
      <SafeAreaView style={styles.ScreenContainer} edges={['left', 'right', 'bottom']}>
        <View style={styles.CenteredContainer}>
          <SellifyIcon name="AlertCircle" size={32} color={COLORS.primaryOrangeHex} />
          <Text style={styles.ErrorText}>Could not load orders.</Text>
          <TouchableOpacity style={styles.RetryBtn} onPress={refetch}>
            <Text style={styles.RetryBtnText}>Retry</Text>
          </TouchableOpacity>
          {!isAuthenticated && (
            <TouchableOpacity
              style={[styles.RetryBtn, { backgroundColor: COLORS.secondaryLightGreyHex, marginTop: 8 }]}
              onPress={() => { setSubmittedEmail(null); setGuestEmail(''); }}>
              <Text style={styles.RetryBtnText}>Use Different Email</Text>
            </TouchableOpacity>
          )}
        </View>
      </SafeAreaView>
    );
  }

  const orderList = Array.isArray(orders) ? orders : [];

  if (orderList.length === 0) {
    return (
      <SafeAreaView style={styles.ScreenContainer} edges={['left', 'right', 'bottom']}>
        <View style={styles.CenteredContainer}>
          <SellifyIcon name="ShoppingBag" size={48} color={COLORS.secondaryLightGreyHex} />
          <Text style={styles.EmptyTitle}>No orders yet</Text>
          <Text style={styles.EmptySubText}>
            {isAuthenticated
              ? 'Your orders will appear here after you place one.'
              : `No orders found for ${submittedEmail}.`}
          </Text>
          {!isAuthenticated && (
            <TouchableOpacity
              style={[styles.RetryBtn, { marginTop: 12 }]}
              onPress={() => { setSubmittedEmail(null); setGuestEmail(''); }}>
              <Text style={styles.RetryBtnText}>Try Another Email</Text>
            </TouchableOpacity>
          )}
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.ScreenContainer} edges={['left', 'right', 'bottom']}>
      <FlatList
        data={orderList}
        keyExtractor={item => String(item.id)}
        contentContainerStyle={styles.ListContainer}
        ListHeaderComponent={
          <View>
            <Text style={styles.PageTitle}>My Orders</Text>
            {!isAuthenticated && (
              <TouchableOpacity
                onPress={() => { setSubmittedEmail(null); setGuestEmail(''); }}
                style={styles.ChangeEmailBtn}>
                <Text style={styles.ChangeEmailText}>Orders for: {submittedEmail}  (change)</Text>
              </TouchableOpacity>
            )}
          </View>
        }
        renderItem={({ item, index }) => {
          const statusStyle = STATUS_COLORS[item.status] || STATUS_COLORS['New'];
          return (
            <MotiView
              from={{ opacity: 0, translateY: 15 }}
              animate={{ opacity: 1, translateY: 0 }}
              transition={{ type: 'spring', damping: 12, stiffness: 80, delay: index * 80 }}>
              <TouchableOpacity
                style={styles.OrderCard}
                onPress={() => navigation.navigate('OrderDetail', {
                  id: item.id,
                  email: isAuthenticated ? undefined : submittedEmail,
                })}>
                <View style={styles.OrderCardHeader}>
                  <View>
                    <Text style={styles.OrderNumber}>Order #{item.order_number}</Text>
                    <Text style={styles.OrderDate}>
                      {item.created_at ? new Date(item.created_at).toLocaleDateString('en-US', {
                        year: 'numeric', month: 'short', day: 'numeric',
                      }) : ''}
                    </Text>
                  </View>
                  <View style={[styles.StatusBadge, { backgroundColor: statusStyle.bg }]}>
                    <Text style={[styles.StatusText, { color: statusStyle.text }]}>{item.status}</Text>
                  </View>
                </View>
                <View style={styles.OrderCardBody}>
                  <View style={styles.OrderDetailRow}>
                    <SellifyIcon name="Package" color={COLORS.secondaryLightGreyHex} size={14} />
                    <Text style={styles.OrderDetailText}>
                      {item.order_items?.length || 0} item{(item.order_items?.length || 0) !== 1 ? 's' : ''}
                    </Text>
                  </View>
                  <Text style={styles.OrderTotal}>${Number(item.order_total || 0).toFixed(2)}</Text>
                </View>
                <View style={styles.OrderCardFooter}>
                  <SellifyIcon name="Truck" color={COLORS.primaryOrangeHex} size={14} />
                  <Text style={styles.PaymentMethod}>{item.payment_method || 'COD'}</Text>
                  <View style={{ flex: 1 }} />
                  <SellifyIcon name="ChevronRight" color={COLORS.secondaryLightGreyHex} size={16} />
                </View>
              </TouchableOpacity>
            </MotiView>
          );
        }}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  ScreenContainer: {
    flex: 1,
    backgroundColor: COLORS.primaryVeryWhiteHex,
  },
  CenteredContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 30,
    gap: 12,
  },
  ErrorText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 16,
    color: COLORS.primaryBlackHex,
  },
  EmptyTitle: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: COLORS.primaryBlackHex,
  },
  EmptySubText: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 13,
    color: COLORS.secondaryLightGreyHex,
    textAlign: 'center',
  },
  EmailInput: {
    backgroundColor: '#F3F3F3',
    borderRadius: 14,
    paddingHorizontal: 16,
    paddingVertical: 12,
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 14,
    color: COLORS.primaryBlackHex,
    borderWidth: 1,
    borderColor: '#E0E0E0',
    width: '100%',
    marginTop: 8,
  },
  RetryBtn: {
    backgroundColor: COLORS.primaryOrangeHex,
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 12,
    marginTop: 4,
  },
  RetryBtnText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    color: COLORS.primaryVeryWhiteHex,
  },
  ListContainer: {
    padding: 20,
    gap: 16,
  },
  PageTitle: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 24,
    color: COLORS.primaryBlackHex,
    marginBottom: 4,
  },
  ChangeEmailBtn: {
    marginBottom: 8,
  },
  ChangeEmailText: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 12,
    color: COLORS.primaryOrangeHex,
  },
  OrderCard: {
    backgroundColor: COLORS.primaryWhiteHex,
    borderRadius: 20,
    padding: 16,
    borderWidth: 1,
    borderColor: '#E5E7EB',
    gap: 12,
  },
  OrderCardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
  },
  OrderNumber: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 16,
    color: COLORS.primaryBlackHex,
  },
  OrderDate: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 12,
    color: COLORS.secondaryLightGreyHex,
    marginTop: 2,
  },
  StatusBadge: {
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 20,
  },
  StatusText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 12,
  },
  OrderCardBody: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  OrderDetailRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  OrderDetailText: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 13,
    color: COLORS.secondaryLightGreyHex,
  },
  OrderTotal: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: COLORS.primaryOrangeHex,
  },
  OrderCardFooter: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    borderTopWidth: 1,
    borderTopColor: '#F3F4F6',
    paddingTop: 10,
  },
  PaymentMethod: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 13,
    color: COLORS.primaryLightGreyHex,
  },
});
