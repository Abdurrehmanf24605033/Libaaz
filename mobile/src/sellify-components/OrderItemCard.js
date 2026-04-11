/**
 * Order item card — adapted from Sellify's OrderItemCard.tsx for Django data.
 * Props: product_name, product_price, quantity, image (relative or absolute URL)
 */
import React from 'react';
import { StyleSheet, Text, View, Image } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { COLORS, FONTFAMILY } from '../sellify-theme';
import { mediaUrl } from '../store/services/libaazApi';

const OrderItemCard = ({ product_name, product_price, quantity, image, variations }) => {
  const imageUri = image ? mediaUrl(image) : '';
  const lineTotal = (Number(product_price || 0) * Number(quantity || 1)).toFixed(2);

  return (
    <LinearGradient
      start={{ x: 0, y: 0 }}
      end={{ x: 1, y: 1 }}
      colors={[COLORS.primaryGreyHex, COLORS.primaryBlackHex]}
      style={styles.CardLinearGradient}>
      <View style={styles.CardInfoContainer}>
        <View style={styles.CardImageInfoContainer}>
          {!!imageUri && (
            <Image source={{ uri: imageUri }} style={styles.Image} />
          )}
          <View>
            <Text style={styles.CardTitle}>{product_name}</Text>
            {variations?.map((v, i) => (
              <Text key={i} style={styles.CardSubtitle}>{v.variation_category}: {v.variation_value}</Text>
            ))}
          </View>
        </View>
        <Text style={styles.CardCurrency}>
          $ <Text style={styles.CardPrice}>{Number(product_price || 0).toFixed(2)}</Text>
        </Text>
      </View>

      {/* Qty row */}
      <View style={styles.CardTableRow}>
        <View style={styles.CardTableRow}>
          <View style={styles.SizeBoxLeft}>
            <Text style={styles.SizeText}>x{quantity}</Text>
          </View>
          <View style={styles.PriceBoxRight}>
            <Text style={styles.PriceCurrency}>
              $ <Text style={styles.Price}>{lineTotal}</Text>
            </Text>
          </View>
        </View>
      </View>
    </LinearGradient>
  );
};

const styles = StyleSheet.create({
  CardLinearGradient: {
    gap: 20,
    padding: 20,
    borderRadius: 25,
  },
  CardInfoContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  CardImageInfoContainer: {
    flexDirection: 'row',
    gap: 20,
    alignItems: 'center',
    flex: 1,
  },
  Image: {
    height: 90,
    width: 90,
    borderRadius: 15,
  },
  CardTitle: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 16,
    color: COLORS.primaryWhiteHex,
    flexShrink: 1,
  },
  CardSubtitle: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 12,
    color: COLORS.secondaryLightGreyHex,
  },
  CardCurrency: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: COLORS.primaryOrangeHex,
  },
  CardPrice: {
    color: COLORS.primaryWhiteHex,
  },
  CardTableRow: {
    flex: 1,
    alignItems: 'center',
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  SizeBoxLeft: {
    backgroundColor: COLORS.primaryBlackHex,
    height: 45,
    flex: 1,
    borderTopLeftRadius: 10,
    borderBottomLeftRadius: 10,
    justifyContent: 'center',
    alignItems: 'center',
    borderRightWidth: 1,
    borderRightColor: COLORS.primaryGreyHex,
  },
  SizeText: {
    fontFamily: FONTFAMILY.poppins_medium,
    color: COLORS.secondaryLightGreyHex,
    fontSize: 16,
  },
  PriceBoxRight: {
    backgroundColor: COLORS.primaryBlackHex,
    height: 45,
    flex: 1,
    borderTopRightRadius: 10,
    borderBottomRightRadius: 10,
    justifyContent: 'center',
    alignItems: 'center',
    borderLeftWidth: 1,
    borderLeftColor: COLORS.primaryGreyHex,
  },
  PriceCurrency: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 16,
    color: COLORS.primaryOrangeHex,
  },
  Price: {
    color: COLORS.primaryWhiteHex,
  },
});

export default OrderItemCard;
