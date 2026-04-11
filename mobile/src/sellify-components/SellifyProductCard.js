/**
 * SellifyProductCard — wider, white-bordered card.
 * Footer row: price on left, then wishlist + compare + add-to-cart icons on right (horizontal).
 */
import React, { useEffect } from 'react';
import {
  Dimensions,
  ImageBackground,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';
import Animated, { useAnimatedStyle, useSharedValue, withSpring } from 'react-native-reanimated';
import { COLORS, FONTFAMILY } from '../sellify-theme';
import { SellifyIcon } from './SellifyIcon';
import { mediaUrl } from '../store/services/libaazApi';

const SW = Dimensions.get('window').width;
// Card fills just under half the screen width with a small margin
const CARD_WIDTH = (SW - 16 * 2 - 14) / 2;   // two columns, 16px side padding, 14px gap
const IMG_SIZE = CARD_WIDTH - 24;               // image square inside padding

const AnimatedTouchable = Animated.createAnimatedComponent(TouchableOpacity);

const SellifyProductCard = ({
  id,
  image = '',
  name = '',
  brand = '',
  average_rating = 0,
  price = 0,
  onCardPress,
  onPlusPressed,
  onWishlistPressed,
  onComparePressed,
  inCart = false,
}) => {
  const opacity = useSharedValue(1);
  useEffect(() => { opacity.value = withSpring(inCart ? 0.65 : 1); }, [inCart]);
  const animStyle = useAnimatedStyle(() => ({ opacity: opacity.value }));

  const imageUri = mediaUrl(image);

  return (
    <View style={styles.card}>
      {/* Tappable area: image + title → navigate to product detail */}
      <TouchableOpacity onPress={onCardPress} activeOpacity={0.85}>
        <ImageBackground
          source={{ uri: imageUri }}
          style={styles.image}
          imageStyle={styles.imageInner}
          resizeMode="cover">
          <View style={styles.ratingBadge}>
            <SellifyIcon name="Star" color={COLORS.primaryOrangeHex} size={12} />
            <Text style={styles.ratingText}>{Number(average_rating).toFixed(1)}</Text>
          </View>
        </ImageBackground>
        <Text style={styles.title} numberOfLines={2}>{name}</Text>
      </TouchableOpacity>

      {/* Footer: price | wishlist  compare  add — independent touch targets */}
      <View style={styles.footer}>
        <Text style={styles.price}>
          $ <Text style={styles.priceNum}>{price}</Text>
        </Text>

        <View style={styles.iconRow}>
          {onWishlistPressed && (
            <TouchableOpacity style={styles.iconBtn} onPress={onWishlistPressed}>
              <SellifyIcon name="Heart" color={COLORS.primaryOrangeHex} size={14} />
            </TouchableOpacity>
          )}
          {onComparePressed && (
            <TouchableOpacity style={styles.iconBtn} onPress={onComparePressed}>
              <SellifyIcon name="ArrowsLeftRight" color={COLORS.primaryOrangeHex} size={14} />
            </TouchableOpacity>
          )}
          <AnimatedTouchable
            style={[styles.addBtn, animStyle]}
            disabled={inCart}
            onPress={onPlusPressed}>
            <SellifyIcon name="Plus" color="#fff" size={16} />
          </AnimatedTouchable>
        </View>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  card: {
    width: CARD_WIDTH,
    backgroundColor: '#fff',
    borderRadius: 20,
    borderWidth: 1.5,
    borderColor: '#F0E8DF',
    padding: 12,
    shadowColor: '#000',
    shadowOpacity: 0.06,
    shadowRadius: 6,
    elevation: 2,
  },
  image: {
    width: IMG_SIZE,
    height: IMG_SIZE,
    borderRadius: 14,
    marginBottom: 10,
    overflow: 'hidden',
    backgroundColor: '#F8F4F0',
  },
  imageInner: {
    borderRadius: 14,
  },
  ratingBadge: {
    position: 'absolute',
    top: 0,
    right: 0,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 3,
    backgroundColor: 'rgba(12,15,20,0.55)',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderBottomLeftRadius: 14,
    borderTopRightRadius: 14,
  },
  ratingText: {
    fontFamily: FONTFAMILY.poppins_medium,
    color: '#fff',
    fontSize: 12,
    lineHeight: 18,
  },
  title: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 14,
    color: COLORS.primaryBlackHex,
    marginBottom: 6,
    minHeight: 38,
  },
  footer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  price: {
    fontFamily: FONTFAMILY.poppins_semibold,
    color: COLORS.primaryOrangeHex,
    fontSize: 15,
  },
  priceNum: {
    color: COLORS.primaryBlackHex,
  },
  iconRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
  },
  iconBtn: {
    backgroundColor: '#FFF0E4',
    padding: 6,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#F0D9C8',
  },
  addBtn: {
    backgroundColor: COLORS.primaryOrangeHex,
    padding: 7,
    borderRadius: 10,
  },
});

export default SellifyProductCard;
