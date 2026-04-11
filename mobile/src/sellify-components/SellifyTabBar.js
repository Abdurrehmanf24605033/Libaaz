/**
 * Sellify-style custom tab bar — stable version using only React Native Animated.
 * No MotiView/reanimated to avoid the "500 pending callbacks" overload.
 */
import React, { useRef, useEffect } from 'react';
import { View, Text, Pressable, Dimensions, Animated } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { COLORS } from '../sellify-theme';
import { SellifyIcon } from './SellifyIcon';

const _spacing = 4;

const ORANGE = '#D17842';

const Badge = ({ count }) => {
  if (!count || count <= 0) return null;
  return (
    <View style={{
      position: 'absolute', top: -2, right: -2, zIndex: 10,
      minWidth: 18, height: 18, borderRadius: 9,
      backgroundColor: ORANGE,
      justifyContent: 'center', alignItems: 'center',
      paddingHorizontal: 4,
      borderWidth: 1.5,
      borderColor: '#fff',
    }}>
      <Text style={{ color: '#fff', fontSize: 9, fontWeight: '700', lineHeight: 11 }}>
        {count > 99 ? '99+' : count}
      </Text>
    </View>
  );
};

const TabItem = ({ item, isSelected, onPress, activeColor, inActiveColor, activeBackgroundColor, inactiveBackgroundColor, badgeCount }) => {
  const bgAnim = useRef(new Animated.Value(isSelected ? 1 : 0)).current;

  useEffect(() => {
    Animated.timing(bgAnim, {
      toValue: isSelected ? 1 : 0,
      duration: 200,
      useNativeDriver: false,
    }).start();
  }, [isSelected]);

  const bgColor = bgAnim.interpolate({
    inputRange: [0, 1],
    outputRange: [inactiveBackgroundColor, activeBackgroundColor],
  });

  return (
    <Animated.View style={{ backgroundColor: bgColor, borderRadius: 50 }}>
      <Pressable
        onPress={onPress}
        style={{
          paddingVertical: _spacing * 3,
          paddingHorizontal: _spacing * 5,
          justifyContent: 'center',
          alignItems: 'center',
          gap: _spacing,
          flexDirection: 'row',
        }}>
        {/* Icon with badge */}
        <View style={{ position: 'relative' }}>
          <SellifyIcon
            name={item.icon}
            color={isSelected ? activeColor : inActiveColor}
            size={20}
          />
          {!isSelected && <Badge count={badgeCount} />}
        </View>
        {isSelected && (
          <Text style={{ color: activeColor, fontSize: 15, fontWeight: '500' }}>
            {item.label}
          </Text>
        )}
      </Pressable>
    </Animated.View>
  );
};

const SellifyTabBar = ({
  data = [],
  selectedIndex = 0,
  onChange = () => {},
  activeColor = '#FFFFFF',
  inActiveColor = '#1D1D1D',
  activeBackgroundColor = '#D17842',
  inactiveBackgroundColor = '#FFFFFF',
  state,
  navigation,
  cartCount = 0,
  wishlistCount = 0,
  compareCount = 0,
}) => {
  const { bottom } = useSafeAreaInsets();

  const tabs = data.length > 0 ? data : (state?.routes?.map((r) => ({
    icon: r.name === 'Home' ? 'House'
      : r.name === 'Cart' ? 'ShoppingCart'
      : r.name === 'Account' ? 'User'
      : r.name === 'Wishlist' ? 'Heart'
      : r.name === 'Compare' ? 'GitCompare'
      : 'House',
    label: r.name,
    route: r.name,
  })) ?? []);

  return (
    <View style={{
      flexDirection: 'row',
      backgroundColor: '#FFFFFF',
      marginBottom: bottom,
      marginHorizontal: Dimensions.get('window').width * 0.05,
      alignItems: 'center',
      justifyContent: 'space-around',
      borderRadius: 50,
      paddingVertical: 12,
    }}>
      {tabs.map((item, index) => {
        const isSelected = state ? state.index === index : selectedIndex === index;
        // Assign the right badge count to each tab by route name
        const route = item.route ?? item.label ?? '';
        const badgeCount =
          route === 'Cart' || item.icon === 'ShoppingCart' ? cartCount
          : route === 'Wishlist' || item.icon === 'Heart' ? wishlistCount
          : route === 'Compare' || item.icon === 'GitCompare' || item.icon === 'ArrowsLeftRight' ? compareCount
          : 0;
        return (
          <TabItem
            key={index}
            item={item}
            isSelected={isSelected}
            activeColor={activeColor}
            inActiveColor={inActiveColor}
            activeBackgroundColor={activeBackgroundColor}
            inactiveBackgroundColor={inactiveBackgroundColor}
            badgeCount={badgeCount}
            onPress={() => {
              onChange(index);
              if (navigation && state) {
                const navRoute = state.routes[index];
                if (navRoute) navigation.navigate(navRoute.name);
              }
            }}
          />
        );
      })}
    </View>
  );
};

export default SellifyTabBar;
