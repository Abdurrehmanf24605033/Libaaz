import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import Ionicons from '@expo/vector-icons/Ionicons';
import { initAuth } from './src/api';
import HomeScreen from './src/screens/HomeScreen';
import ShopScreen from './src/screens/ShopScreen';
import CartScreen from './src/screens/CartScreen';
import ProductDetailScreen from './src/screens/ProductDetailScreen';
import CheckoutScreen from './src/screens/CheckoutScreen';
import OrdersScreen from './src/screens/OrdersScreen';
import OrderDetailScreen from './src/screens/OrderDetailScreen';
import WishlistScreen from './src/screens/WishlistScreen';
import CompareScreen from './src/screens/CompareScreen';
import AppHeader from './src/components/AppHeader';
import { colors } from './src/theme';
import { ErrorBoundary } from './src/components/ErrorBoundary';
import { ToastProvider } from './src/contexts/ToastContext';
import { HeaderRefreshContext } from './src/contexts/HeaderRefreshContext';

const Stack = createNativeStackNavigator();
const Tab = createBottomTabNavigator();

const tabBarOptions = {
  tabBarActiveTintColor: colors.primary,
  tabBarInactiveTintColor: '#94a3b8',
  tabBarStyle: {
    backgroundColor: '#ffffff',
    borderTopWidth: 0,
    elevation: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: -4 },
    shadowOpacity: 0.06,
    shadowRadius: 12,
    height: 52,
    paddingTop: 4,
    paddingBottom: 4,
  },
  tabBarLabelStyle: { fontSize: 11, fontWeight: '600' },
  tabBarItemStyle: { paddingVertical: 2 },
  tabBarIconStyle: { marginBottom: -2 },
  headerStyle: {
    backgroundColor: '#ffffff',
    elevation: 0,
    shadowColor: 'transparent',
    borderBottomWidth: 1,
    borderBottomColor: '#f1f5f9',
  },
  headerTintColor: colors.primary,
  headerTitleStyle: { fontSize: 18, fontWeight: '700', color: '#1e293b' },
  headerShadowVisible: false,
};

function MainTabs({ cartCount, wishlistCount, compareCount, onCartUpdate }) {
  const iconSize = 22;
  return (
    <Tab.Navigator screenOptions={tabBarOptions}>
      <Tab.Screen
        name="Home"
        options={{ title: 'Home', tabBarIcon: ({ color }) => <Ionicons name="home-outline" size={iconSize} color={color} /> }}
      >
        {() => <HomeScreen onCartUpdate={onCartUpdate} />}
      </Tab.Screen>
      <Tab.Screen
        name="Shop"
        options={{ title: 'Shop', tabBarIcon: ({ color }) => <Ionicons name="apps-outline" size={iconSize} color={color} /> }}
      >
        {() => <ShopScreen onCartUpdate={onCartUpdate} />}
      </Tab.Screen>
      <Tab.Screen
        name="Wishlist"
        options={{
          title: 'Wishlist',
          tabBarIcon: ({ color }) => <Ionicons name="heart-outline" size={iconSize} color={color} />,
          ...(wishlistCount > 0 && { tabBarBadge: wishlistCount }),
        }}
      >
        {() => <WishlistScreen />}
      </Tab.Screen>
      <Tab.Screen
        name="Compare"
        options={{
          title: 'Compare',
          tabBarIcon: ({ color }) => <Ionicons name="swap-horizontal-outline" size={iconSize} color={color} />,
          ...(compareCount > 0 && { tabBarBadge: compareCount }),
        }}
      >
        {() => <CompareScreen />}
      </Tab.Screen>
      <Tab.Screen
        name="Cart"
        options={{
          title: 'Cart',
          tabBarIcon: ({ color }) => <Ionicons name="cart-outline" size={iconSize} color={color} />,
          ...(cartCount > 0 && { tabBarBadge: cartCount }),
        }}
      >
        {() => <CartScreen onCartUpdate={onCartUpdate} />}
      </Tab.Screen>
    </Tab.Navigator>
  );
}

export default function App() {
  const [ready, setReady] = useState(false);
  const [cartCount, setCartCount] = useState(0);
  const [wishlistCount, setWishlistCount] = useState(0);
  const [compareCount, setCompareCount] = useState(0);

  useEffect(() => {
    let cancelled = false;
    const timer = setTimeout(() => {
      if (!cancelled) setReady(true);
    }, 800);
    initAuth()
      .then(() => { if (!cancelled) setReady(true); })
      .catch(() => { if (!cancelled) setReady(true); })
      .finally(() => clearTimeout(timer));
    return () => { cancelled = true; clearTimeout(timer); };
  }, []);

  const refreshHeaderCounts = async () => {
    try {
      const api = require('./src/api');
      const [cartData, wishlistData, compareData] = await Promise.all([
        api.getCart().catch(() => ({ count: 0 })),
        api.getWishlist().catch(() => []),
        api.getCompare().catch(() => ({ products: [] })),
      ]);
      setCartCount(Number(cartData?.count) || 0);
      setWishlistCount(Array.isArray(wishlistData) ? wishlistData.length : 0);
      const compareList = Array.isArray(compareData) ? compareData : (compareData?.products || []);
      setCompareCount(compareList.length);
    } catch (_) {
      setCartCount(0);
      setWishlistCount(0);
      setCompareCount(0);
    }
  };

  if (!ready) {
    return (
      <View style={loadingStyles.container}>
        <StatusBar style="dark" />
        <Text style={loadingStyles.title}>Libaaz</Text>
        <Text style={loadingStyles.sub}>Loading...</Text>
      </View>
    );
  }

  return (
    <ErrorBoundary>
      <SafeAreaProvider>
        <ToastProvider>
          <HeaderRefreshContext.Provider value={refreshHeaderCounts}>
            <NavigationContainer>
              <StatusBar style="dark" />
              <Stack.Navigator
              screenOptions={{
                headerStyle: {
                  backgroundColor: '#ffffff',
                  borderBottomWidth: 1,
                  borderBottomColor: '#f1f5f9',
                  elevation: 0,
                  shadowColor: 'transparent',
                },
                headerTintColor: colors.primary,
                headerTitleStyle: { fontSize: 18, fontWeight: '700', color: '#1e293b' },
                headerShadowVisible: false,
              }}
            >
              <Stack.Screen
                name="MainTabs"
                options={{
                  headerShown: true,
                  header: () => <AppHeader cartCount={cartCount} wishlistCount={wishlistCount} compareCount={compareCount} onRefresh={refreshHeaderCounts} />,
                }}
              >
                {() => <MainTabs cartCount={cartCount} wishlistCount={wishlistCount} compareCount={compareCount} onCartUpdate={refreshHeaderCounts} />}
              </Stack.Screen>
              <Stack.Screen name="ProductDetail" options={{ title: 'Product' }}>
                {() => <ProductDetailScreen onCartUpdate={refreshHeaderCounts} />}
              </Stack.Screen>
              <Stack.Screen name="Checkout" options={{ title: 'Checkout' }} component={CheckoutScreen} />
              <Stack.Screen name="Orders" options={{ title: 'My Orders' }} component={OrdersScreen} />
              <Stack.Screen name="OrderDetail" options={{ title: 'Order' }} component={OrderDetailScreen} />
              </Stack.Navigator>
            </NavigationContainer>
          </HeaderRefreshContext.Provider>
        </ToastProvider>
      </SafeAreaProvider>
    </ErrorBoundary>
  );
}

const loadingStyles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.primaryLight,
    justifyContent: 'center',
    alignItems: 'center',
  },
  title: { fontSize: 28, fontWeight: '700', color: colors.primary, marginBottom: 8 },
  sub: { fontSize: 16, color: colors.textMuted },
});
