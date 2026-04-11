/**
 * Checkout screen — no login required.
 * Email is collected as a form input.
 * Submits order to Django via createOrder endpoint.
 * After success the order appears in the Django admin.
 */
import React, { useState } from 'react';
import {
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
  Alert,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useNavigation } from '@react-navigation/native';
import { MotiView } from 'moti';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { COLORS, FONTFAMILY } from '../sellify-theme';
import { SellifyIcon } from '../sellify-components/SellifyIcon';
import { useGetCartQuery, useCreateOrderMutation } from '../store/services/libaazApi';

const LAST_EMAIL_KEY = '@libaaz_last_order_email';

const Field = ({ label, value, onChangeText, keyboardType, autoCapitalize, placeholder, required }) => (
  <View style={styles.FieldContainer}>
    <Text style={styles.FieldLabel}>{label}{required ? ' *' : ''}</Text>
    <TextInput
      style={styles.FieldInput}
      value={value}
      onChangeText={onChangeText}
      placeholder={placeholder ?? label}
      placeholderTextColor={COLORS.secondaryLightGreyHex}
      keyboardType={keyboardType ?? 'default'}
      autoCapitalize={autoCapitalize ?? 'words'}
    />
  </View>
);

export default function SellifyCheckoutScreen() {
  const navigation = useNavigation();
  const { data: cartData } = useGetCartQuery();
  const [createOrder, { isLoading }] = useCreateOrderMutation();

  const cartItems = cartData?.items ?? [];
  const cartTotal = cartData?.total ?? 0;

  const [form, setForm] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    address_line_1: '',
    address_line_2: '',
    city: '',
    state: '',
    country: '',
  });

  const set = (key) => (val) => setForm(f => ({ ...f, [key]: val }));

  const handlePlaceOrder = async () => {
    if (!form.first_name.trim() || !form.last_name.trim()) {
      Alert.alert('Checkout', 'First and last name are required.');
      return;
    }
    if (!form.email.trim()) {
      Alert.alert('Checkout', 'Email is required to place an order.');
      return;
    }
    if (!form.phone.trim()) {
      Alert.alert('Checkout', 'Phone number is required.');
      return;
    }
    if (!form.address_line_1.trim()) {
      Alert.alert('Checkout', 'Delivery address is required.');
      return;
    }
    if (cartItems.length === 0) {
      Alert.alert('Checkout', 'Your cart is empty.');
      return;
    }

    try {
      const result = await createOrder({
        ...form,
        payment_method: 'COD',
      }).unwrap();
      // Save email so Orders screen can look up guest orders
      await AsyncStorage.setItem(LAST_EMAIL_KEY, form.email.trim().toLowerCase());
      Alert.alert(
        'Order Placed!',
        `Order #${result.order_number ?? ''} confirmed. Thank you!`,
        [{ text: 'View Orders', onPress: () => navigation.navigate('Orders') }]
      );
    } catch (e) {
      const msg = e?.data?.error ?? e?.data?.detail ?? 'Failed to place order. Please try again.';
      Alert.alert('Error', msg);
    }
  };

  return (
    <SafeAreaView style={styles.ScreenContainer}>
      <StatusBar backgroundColor={COLORS.primaryBlackHex} barStyle="dark-content" />
      <ScrollView
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
        contentContainerStyle={styles.ScrollViewFlex}>

        {/* ── Delivery Info ── */}
        <MotiView
          from={{ opacity: 0, transform: [{ translateY: 12 }] }}
          animate={{ opacity: 1, transform: [{ translateY: 0 }] }}
          transition={{ type: 'spring', damping: 15, stiffness: 80 }}
          style={styles.Section}>
          <View style={styles.SectionHeader}>
            <SellifyIcon name="MapPin" color={COLORS.primaryOrangeHex} size={20} />
            <Text style={styles.SectionTitle}>Delivery Information</Text>
          </View>

          <View style={styles.Row}>
            <View style={{ flex: 1 }}>
              <Field label="First Name" value={form.first_name} onChangeText={set('first_name')} required />
            </View>
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Field label="Last Name" value={form.last_name} onChangeText={set('last_name')} required />
            </View>
          </View>

          <Field label="Email" value={form.email} onChangeText={set('email')}
            keyboardType="email-address" autoCapitalize="none" required />
          <Field label="Phone" value={form.phone} onChangeText={set('phone')} keyboardType="phone-pad" autoCapitalize="none" required />
          <Field label="Address" value={form.address_line_1} onChangeText={set('address_line_1')} required />
          <Field label="Apt / Suite (optional)" value={form.address_line_2} onChangeText={set('address_line_2')} />

          <View style={styles.Row}>
            <View style={{ flex: 1 }}>
              <Field label="City" value={form.city} onChangeText={set('city')} />
            </View>
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Field label="State" value={form.state} onChangeText={set('state')} />
            </View>
          </View>
          <Field label="Country" value={form.country} onChangeText={set('country')} />
        </MotiView>

        {/* ── Payment ── */}
        <MotiView
          from={{ opacity: 0, transform: [{ translateY: 12 }] }}
          animate={{ opacity: 1, transform: [{ translateY: 0 }] }}
          transition={{ type: 'spring', damping: 15, stiffness: 80, delay: 150 }}
          style={styles.Section}>
          <View style={styles.SectionHeader}>
            <SellifyIcon name="CreditCard" color={COLORS.primaryOrangeHex} size={20} />
            <Text style={styles.SectionTitle}>Payment Method</Text>
          </View>
          <View style={styles.PaymentOption}>
            <SellifyIcon name="Truck" color={COLORS.primaryOrangeHex} size={18} />
            <Text style={styles.PaymentText}>Cash on Delivery (COD)</Text>
            <SellifyIcon name="CheckCircle" color={COLORS.primaryOrangeHex} size={18} />
          </View>
        </MotiView>

        {/* ── Order Summary ── */}
        <MotiView
          from={{ opacity: 0, transform: [{ translateY: 12 }] }}
          animate={{ opacity: 1, transform: [{ translateY: 0 }] }}
          transition={{ type: 'spring', damping: 15, stiffness: 80, delay: 250 }}
          style={styles.Section}>
          <View style={styles.SectionHeader}>
            <SellifyIcon name="ShoppingBag" color={COLORS.primaryOrangeHex} size={20} />
            <Text style={styles.SectionTitle}>Order Summary</Text>
          </View>
          {cartItems.map(item => (
            <View key={item.id} style={styles.SummaryRow}>
              <Text style={styles.SummaryItemName} numberOfLines={1}>
                {item.product_name} × {item.quantity}
              </Text>
              <Text style={styles.SummaryItemPrice}>${Number(item.sub_total).toFixed(2)}</Text>
            </View>
          ))}
          <View style={[styles.SummaryRow, styles.TotalRow]}>
            <Text style={styles.TotalLabel}>Total</Text>
            <Text style={styles.TotalPrice}>${Number(cartTotal).toFixed(2)}</Text>
          </View>
        </MotiView>

        {/* ── Place Order button ── */}
        <View style={styles.PlaceOrderWrapper}>
          <TouchableOpacity
            style={[styles.PlaceOrderBtn, { opacity: isLoading ? 0.6 : 1 }]}
            onPress={handlePlaceOrder}
            disabled={isLoading}>
            {isLoading
              ? <ActivityIndicator color={COLORS.primaryVeryWhiteHex} />
              : <Text style={styles.PlaceOrderText}>Place Order</Text>}
          </TouchableOpacity>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  ScreenContainer: {
    flex: 1,
    backgroundColor: COLORS.primaryWhiteHex,
  },
  ScrollViewFlex: {
    padding: 20,
    gap: 16,
    paddingBottom: 40,
  },
  Section: {
    backgroundColor: COLORS.primaryVeryWhiteHex,
    borderRadius: 20,
    padding: 18,
    shadowColor: '#000',
    shadowOpacity: 0.04,
    shadowRadius: 8,
    elevation: 2,
  },
  SectionHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 16,
  },
  SectionTitle: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 16,
    color: COLORS.primaryBlackHex,
  },
  Row: {
    flexDirection: 'row',
  },
  FieldContainer: {
    marginBottom: 12,
  },
  FieldLabel: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 12,
    color: COLORS.primaryLightGreyHex,
    marginBottom: 4,
  },
  FieldInput: {
    backgroundColor: '#F3F3F3',
    borderRadius: 12,
    paddingHorizontal: 14,
    paddingVertical: 10,
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 14,
    color: COLORS.primaryBlackHex,
    borderWidth: 1,
    borderColor: '#E8E8E8',
  },
  PaymentOption: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    backgroundColor: '#FFF8F3',
    borderRadius: 12,
    padding: 14,
    borderWidth: 1,
    borderColor: COLORS.primaryOrangeHex + '40',
  },
  PaymentText: {
    flex: 1,
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 14,
    color: COLORS.primaryBlackHex,
  },
  SummaryRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 6,
  },
  SummaryItemName: {
    flex: 1,
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 13,
    color: COLORS.primaryLightGreyHex,
    marginRight: 8,
  },
  SummaryItemPrice: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 13,
    color: COLORS.primaryBlackHex,
  },
  TotalRow: {
    borderTopWidth: 1,
    borderTopColor: '#F0F0F0',
    marginTop: 8,
    paddingTop: 12,
  },
  TotalLabel: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 16,
    color: COLORS.primaryBlackHex,
  },
  TotalPrice: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: COLORS.primaryOrangeHex,
  },
  PlaceOrderWrapper: {
    marginTop: 8,
  },
  PlaceOrderBtn: {
    backgroundColor: COLORS.primaryOrangeHex,
    borderRadius: 20,
    paddingVertical: 18,
    alignItems: 'center',
    justifyContent: 'center',
  },
  PlaceOrderText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: COLORS.primaryVeryWhiteHex,
  },
});
