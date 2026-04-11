import React from 'react';
import {
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  View,
  TouchableOpacity,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useNavigation } from '@react-navigation/native';
import { COLORS } from '../sellify-theme';
import EmptyListAnimation from '../sellify-components/EmptyListAnimation';
import PaymentFooter from '../sellify-components/PaymentFooter';
import SellifyCartItem from '../sellify-components/SellifyCartItem';
import {
  useGetCartQuery,
  useUpdateCartItemMutation,
  useRemoveCartItemMutation,
} from '../store/services/libaazApi';

export default function SellifyCartScreen() {
  const navigation = useNavigation();

  const { data: cartData, isLoading } = useGetCartQuery(undefined, {
    refetchOnFocus: true,
    refetchOnMountOrArgChange: true,
  });
  const [updateItem] = useUpdateCartItemMutation();
  const [removeItem] = useRemoveCartItemMutation();

  const cartItems = cartData?.items ?? [];
  const cartTotal = cartData?.total ?? 0;

  const handleIncrement = async (item) => {
    await updateItem({ itemId: item.id, quantity: item.quantity + 1 });
  };

  const handleDecrement = async (item) => {
    if (item.quantity <= 1) {
      await removeItem(item.id);
    } else {
      await updateItem({ itemId: item.id, quantity: item.quantity - 1 });
    }
  };

  if (isLoading) {
    return (
      <SafeAreaView style={s.screen}>
        <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
          <ActivityIndicator size="large" color={COLORS.primaryOrangeHex} />
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={s.screen}>
      <StatusBar backgroundColor={COLORS.primaryWhiteHex} barStyle="dark-content" />
      <ScrollView showsVerticalScrollIndicator={false} contentContainerStyle={s.scroll}>
        <View style={s.inner}>
          <View style={s.itemContainer}>
            {cartItems.length === 0 ? (
              <EmptyListAnimation title="Cart is Empty" />
            ) : (
              <View style={s.list}>
                {cartItems.map(item => (
                  <SellifyCartItem
                    key={item.id}
                    item={item}
                    onIncrement={() => handleIncrement(item)}
                    onDecrement={() => handleDecrement(item)}
                  />
                ))}
              </View>
            )}
          </View>

          {cartItems.length > 0 && (
            <View style={{ paddingVertical: 19 }}>
              <PaymentFooter
                buttonPressHandler={() => navigation.navigate('Checkout')}
                buttonTitle="Order Now"
                price={String(cartTotal)}
              />
            </View>
          )}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const s = StyleSheet.create({
  screen: { flex: 1, backgroundColor: COLORS.primaryWhiteHex },
  scroll: { flexGrow: 1 },
  inner: { flex: 1, justifyContent: 'space-between', minHeight: 600 },
  itemContainer: { flex: 1 },
  list: { paddingHorizontal: 20, gap: 20 },
});
