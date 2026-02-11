import React, { useState, useEffect } from 'react';
import { View, Text, ScrollView, TextInput, TouchableOpacity, StyleSheet, Alert, Modal, Pressable } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { getCart, createOrder } from '../api';
import { colors, spacing, fontSize } from '../theme';

export default function CheckoutScreen() {
  const navigation = useNavigation();
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [address, setAddress] = useState('');
  const [addressLat, setAddressLat] = useState('');
  const [addressLng, setAddressLng] = useState('');
  const [addressModalVisible, setAddressModalVisible] = useState(false);
  const [addressSearch, setAddressSearch] = useState('');

  useEffect(() => {
    getCart()
      .then((data) => {
        setItems(data?.items || []);
        setTotal(Number(data?.total) || 0);
      })
      .catch(() => setItems([]))
      .finally(() => setLoading(false));
  }, []);

  const openAddressModal = () => {
    setAddressSearch(address || '');
    setAddressModalVisible(true);
  };

  const selectAddress = () => {
    const chosen = (addressSearch && addressSearch.trim()) ? addressSearch.trim() : address;
    if (chosen) setAddress(chosen);
    setAddressModalVisible(false);
  };

  const handlePlaceOrder = async () => {
    if (items.length === 0) {
      Alert.alert('Cart empty', 'Add items to cart first.');
      return;
    }
    const required = { name, email, phone, address };
    const missing = Object.entries(required).filter(([, v]) => !String(v).trim()).map(([k]) => k);
    if (missing.length) {
      Alert.alert('Missing fields', missing.join(', '));
      return;
    }
    const lat = addressLat.trim() ? parseFloat(addressLat, 10) : null;
    const lng = addressLng.trim() ? parseFloat(addressLng, 10) : null;
    setSubmitting(true);
    try {
      const fullName = name.trim();
      const first = fullName.split(/\s+/)[0] || fullName;
      const last = fullName.split(/\s+/).slice(1).join(' ') || '';
      await createOrder({
        first_name: first,
        last_name: last,
        email: email.trim(),
        phone: phone.trim(),
        address_line_1: address.trim(),
        address_line_2: '',
        city: '',
        state: '',
        country: '',
        payment_method: 'COD',
        order_note: '',
        coupon_code: '',
        ...(lat != null && !Number.isNaN(lat) && { address_lat: lat }),
        ...(lng != null && !Number.isNaN(lng) && { address_lng: lng }),
      });
      Alert.alert('Order placed', 'Thank you! Your order has been placed.', [
        { text: 'OK', onPress: () => navigation.replace('MainTabs') },
      ]);
    } catch (e) {
      const msg = e.response?.data?.detail || (e.response?.data && JSON.stringify(e.response.data)) || 'Order failed.';
      Alert.alert('Error', typeof msg === 'object' ? JSON.stringify(msg) : msg);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <View style={styles.centered}><Text style={styles.muted}>Loading...</Text></View>;
  if (items.length === 0) return <View style={styles.centered}><Text style={styles.muted}>Cart is empty.</Text></View>;

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.sectionTitle}>Delivery details</Text>
      <Text style={styles.label}>Name</Text>
      <TextInput style={styles.input} placeholder="Your full name *" value={name} onChangeText={setName} placeholderTextColor={colors.textMuted} />
      <Text style={styles.label}>Phone Number</Text>
      <TextInput style={styles.input} placeholder="Your phone number *" value={phone} onChangeText={setPhone} keyboardType="phone-pad" placeholderTextColor={colors.textMuted} />
      <Text style={styles.label}>Email</Text>
      <TextInput style={styles.input} placeholder="Your email *" value={email} onChangeText={setEmail} keyboardType="email-address" placeholderTextColor={colors.textMuted} />
      <Text style={styles.label}>Address</Text>
      <TouchableOpacity style={styles.addressTrigger} onPress={openAddressModal}>
        <Text style={address ? styles.addressTriggerText : styles.addressTriggerPlaceholder} numberOfLines={2}>
          {address || 'Click to search and select your location'}
        </Text>
      </TouchableOpacity>

      <Modal visible={addressModalVisible} transparent animationType="fade">
        <Pressable style={styles.modalOverlay} onPress={() => setAddressModalVisible(false)}>
          <Pressable style={styles.modalBox} onPress={(e) => e.stopPropagation()}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Search and select your location</Text>
              <TouchableOpacity onPress={() => setAddressModalVisible(false)}>
                <Text style={styles.modalClose}>×</Text>
              </TouchableOpacity>
            </View>
            <View style={styles.modalBody}>
              <TextInput
                style={styles.input}
                placeholder="Type or search address (e.g. street, city)"
                value={addressSearch}
                onChangeText={setAddressSearch}
                placeholderTextColor={colors.textMuted}
              />
              <Text style={styles.modalHint}>Enter your address above, then tap Select.</Text>
            </View>
            <View style={styles.modalFooter}>
              <TouchableOpacity style={styles.selectBtn} onPress={selectAddress}>
                <Text style={styles.selectBtnText}>Select</Text>
              </TouchableOpacity>
            </View>
          </Pressable>
        </Pressable>
      </Modal>

      <View style={styles.totalRow}>
        <Text style={styles.totalLabel}>Total:</Text>
        <Text style={styles.totalAmount}>${total.toFixed(2)}</Text>
      </View>
      <TouchableOpacity style={[styles.btn, submitting && styles.btnDisabled]} onPress={handlePlaceOrder} disabled={submitting}>
        <Text style={styles.btnText}>{submitting ? 'Placing order...' : 'Place order (COD)'}</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  content: { padding: spacing.lg, paddingBottom: spacing.xl },
  centered: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  muted: { color: colors.textMuted },
  sectionTitle: { fontSize: fontSize.xl, fontWeight: '700', marginBottom: spacing.md, color: colors.text },
  label: { fontSize: fontSize.md, fontWeight: '600', marginBottom: 4, color: colors.text },
  input: { borderWidth: 1, borderColor: colors.border, borderRadius: 8, padding: spacing.md, marginBottom: spacing.sm, fontSize: fontSize.lg },
  addressTrigger: {
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 8,
    padding: spacing.md,
    marginBottom: spacing.sm,
    backgroundColor: colors.cardBg || '#f8fafc',
    minHeight: 48,
    justifyContent: 'center',
  },
  addressTriggerText: { fontSize: fontSize.lg, color: colors.text },
  addressTriggerPlaceholder: { fontSize: fontSize.lg, color: colors.textMuted },
  totalRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginTop: spacing.lg, marginBottom: spacing.md },
  totalLabel: { fontSize: fontSize.lg, fontWeight: '600' },
  totalAmount: { fontSize: 22, fontWeight: '700', color: colors.primary },
  btn: { backgroundColor: colors.primary, paddingVertical: spacing.md, borderRadius: 8, alignItems: 'center' },
  btnDisabled: { opacity: 0.7 },
  btnText: { color: '#fff', fontWeight: '600', fontSize: fontSize.lg },
  modalOverlay: { flex: 1, backgroundColor: 'rgba(0,0,0,0.5)', justifyContent: 'center', alignItems: 'center', padding: spacing.lg },
  modalBox: { backgroundColor: '#fff', borderRadius: 12, maxWidth: 400, width: '100%', overflow: 'hidden' },
  modalHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', padding: spacing.md, borderBottomWidth: 1, borderBottomColor: colors.border },
  modalTitle: { fontSize: fontSize.lg, fontWeight: '700', color: colors.text, flex: 1 },
  modalClose: { fontSize: 28, color: colors.text, paddingHorizontal: spacing.sm },
  modalBody: { padding: spacing.md },
  modalHint: { fontSize: fontSize.sm, color: colors.textMuted, marginTop: spacing.sm },
  modalFooter: { padding: spacing.md, borderTopWidth: 1, borderTopColor: colors.border },
  selectBtn: { backgroundColor: colors.primary, paddingVertical: spacing.md, borderRadius: 8, alignItems: 'center' },
  selectBtnText: { color: '#fff', fontWeight: '600', fontSize: fontSize.lg },
});
