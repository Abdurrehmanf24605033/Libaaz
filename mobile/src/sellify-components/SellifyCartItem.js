/**
 * Exact copy of Sellify's CartItem.tsx — adapted for Django's server-side cart.
 *
 * Django cart item fields:
 *   item.id             – cart item pk
 *   item.product_name   – product name
 *   item.product_price  – unit price (string)
 *   item.product_image  – absolute image URL from Django
 *   item.quantity       – current quantity
 *   item.sub_total      – line total
 */
import React from 'react';
import { StyleSheet, Text, View, Image, TouchableOpacity } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { COLORS, FONTFAMILY } from '../sellify-theme';
import { SellifyIcon } from './SellifyIcon';
import { mediaUrl } from '../store/services/libaazApi';

const SellifyCartItem = ({ item, onIncrement, onDecrement }) => {
  const imageUri = item.product_image
    ? (String(item.product_image).startsWith('http') ? item.product_image : mediaUrl(item.product_image))
    : '';

  return (
    <LinearGradient
      start={{ x: 0, y: 0 }}
      end={{ x: 1, y: 1 }}
      colors={[COLORS.primaryVeryWhiteHex, COLORS.primaryVeryWhiteHex]}
      style={styles.CartItemSingleLinearGradient}>
      <View>
        <Image source={{ uri: imageUri }} style={styles.CartItemSingleImage} />
      </View>
      <View style={styles.CartItemSingleInfoContainer}>
        <View>
          <Text style={styles.CartItemTitle}>{item.product_name}</Text>
          <Text style={styles.CartItemSubtitle}>
            ${Number(item.product_price).toFixed(2)}
          </Text>
        </View>
        <View style={styles.CartItemSingleSizeValueContainer}>
          <Text style={styles.SizeCurrency}>
            $<Text style={styles.SizePrice}> {Number(item.sub_total).toFixed(2)}</Text>
          </Text>
        </View>
        <View style={styles.CartItemSingleQuantityContainer}>
          <TouchableOpacity style={styles.CartItemIcon} onPress={onDecrement}>
            <SellifyIcon name="Minus" color={COLORS.primaryWhiteHex} size={10} />
          </TouchableOpacity>
          <View style={styles.CartItemQuantityContainer}>
            <Text style={styles.CartItemQuantityText}>{item.quantity}</Text>
          </View>
          <TouchableOpacity style={styles.CartItemIcon} onPress={onIncrement}>
            <SellifyIcon name="Plus" color={COLORS.primaryWhiteHex} size={10} />
          </TouchableOpacity>
        </View>
      </View>
    </LinearGradient>
  );
};

const styles = StyleSheet.create({
  CartItemSingleLinearGradient: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 12,
    gap: 12,
    borderRadius: 25,
  },
  CartItemSingleImage: {
    height: 150,
    width: 150,
    borderRadius: 20,
  },
  CartItemSingleInfoContainer: {
    flex: 1,
    alignSelf: 'stretch',
    justifyContent: 'space-around',
  },
  CartItemTitle: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 18,
    color: COLORS.primaryDarkGreyHex,
  },
  CartItemSubtitle: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 12,
    color: COLORS.secondaryLightGreyHex,
  },
  CartItemSingleSizeValueContainer: {
    flexDirection: 'row',
    justifyContent: 'space-evenly',
    alignItems: 'center',
    paddingVertical: 12,
  },
  SizeCurrency: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: COLORS.primaryOrangeHex,
  },
  SizePrice: {
    color: COLORS.primaryGreyHex,
  },
  CartItemSingleQuantityContainer: {
    flexDirection: 'row',
    justifyContent: 'space-evenly',
    alignItems: 'center',
  },
  CartItemIcon: {
    backgroundColor: COLORS.primaryOrangeHex,
    padding: 12,
    borderRadius: 10,
  },
  CartItemQuantityContainer: {
    backgroundColor: COLORS.primaryVeryWhiteHex,
    width: 80,
    borderRadius: 10,
    borderWidth: 2,
    borderColor: COLORS.primaryOrangeHex,
    alignItems: 'center',
    paddingVertical: 4,
  },
  CartItemQuantityText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 16,
    color: COLORS.primaryGreyHex,
  },
});

export default SellifyCartItem;
