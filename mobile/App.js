import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { GestureHandlerRootView } from 'react-native-gesture-handler';
import { Provider } from 'react-redux';
import { PersistGate } from 'redux-persist/integration/react';
import { useFonts } from 'expo-font';
import * as SplashScreen from 'expo-splash-screen';

import { store, persistor } from './src/store/store';
import { initAuth } from './src/api';

// ─── Sellify UI screens (new Moti/RTK-powered) ───────────────────────────────
import SellifyHomeScreen from './src/sellify-screens/SellifyHomeScreen';
import SellifyProductDetailScreen from './src/sellify-screens/SellifyProductDetailScreen';
import SellifyCartScreen from './src/sellify-screens/SellifyCartScreen';
import SellifyCheckoutScreen from './src/sellify-screens/SellifyCheckoutScreen';
import SellifyOrdersScreen from './src/sellify-screens/SellifyOrdersScreen';
import SellifyOrderDetailScreen from './src/sellify-screens/SellifyOrderDetailScreen';
import SellifyLoginScreen from './src/sellify-screens/SellifyLoginScreen';
import SellifyRegisterScreen from './src/sellify-screens/SellifyRegisterScreen';
import SellifyAccountScreen from './src/sellify-screens/SellifyAccountScreen';
import SellifyTabBar from './src/sellify-components/SellifyTabBar';
import { SellifyIcon } from './src/sellify-components/SellifyIcon';
import { COLORS, FONTFAMILY } from './src/sellify-theme';

// ─── Existing Libaaz screens (kept intact) ───────────────────────────────────
import WishlistScreen from './src/screens/WishlistScreen';
import CompareScreen from './src/screens/CompareScreen';
import AppHeader from './src/components/AppHeader';
import { ErrorBoundary } from './src/components/ErrorBoundary';
import { ToastProvider } from './src/contexts/ToastContext';
import { HeaderRefreshContext } from './src/contexts/HeaderRefreshContext';

SplashScreen.preventAutoHideAsync();

const Stack = createNativeStackNavigator();
const Tab = createBottomTabNavigator();

const TAB_DATA = [
  { icon: 'House', label: 'Home', route: 'Home' },
  { icon: 'ShoppingCart', label: 'Cart', route: 'Cart' },
  { icon: 'GitCompare', label: 'Compare', route: 'Compare' },
  { icon: 'Heart', label: 'Wishlist', route: 'Wishlist' },
  { icon: 'User', label: 'Account', route: 'Account' },
];

function MainTabs({ cartCount, wishlistCount, compareCount, onCartUpdate }) {
  const [selectedIndex, setSelectedIndex] = useState(0);

  return (
    <Tab.Navigator
      screenOptions={{ headerShown: false }}
      tabBar={(props) => (
        <SellifyTabBar
          data={TAB_DATA}
          selectedIndex={selectedIndex}
          onChange={(i) => setSelectedIndex(i)}
          cartCount={cartCount}
          wishlistCount={wishlistCount}
          compareCount={compareCount}
          {...props}
        />
      )}>
      <Tab.Screen name="Home">
        {() => <SellifyHomeScreen onCartUpdate={onCartUpdate} />}
      </Tab.Screen>
      <Tab.Screen name="Cart">
        {() => <SellifyCartScreen onCartUpdate={onCartUpdate} />}
      </Tab.Screen>
      <Tab.Screen name="Compare">
        {() => <CompareScreen />}
      </Tab.Screen>
      <Tab.Screen name="Wishlist">
        {() => <WishlistScreen />}
      </Tab.Screen>
      <Tab.Screen name="Account">
        {() => <SellifyAccountScreen />}
      </Tab.Screen>
    </Tab.Navigator>
  );
}

function RootNavigator() {
  const [cartCount, setCartCount] = useState(0);
  const [wishlistCount, setWishlistCount] = useState(0);
  const [compareCount, setCompareCount] = useState(0);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    // Give AsyncStorage at most 1.5s to restore auth state, then proceed regardless
    let done = false;
    const fallback = setTimeout(() => { if (!done) { done = true; setReady(true); } }, 1500);
    initAuth()
      .catch(() => {})
      .finally(() => { if (!done) { done = true; clearTimeout(fallback); setReady(true); } });
  }, []);

  const refreshHeaderCounts = async () => {
    try {
      const api = require('./src/api');
      const [cartData, wishlistData, compareData] = await Promise.all([
        api.getCart().catch(() => ({ count: 0 })),
        api.getWishlist().catch(() => []),
        api.getCompare().catch(() => []),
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
      <ToastProvider>
        <HeaderRefreshContext.Provider value={refreshHeaderCounts}>
          <NavigationContainer>
            <StatusBar style="dark" />
            <Stack.Navigator
              screenOptions={{
                headerStyle: {
                  backgroundColor: COLORS.primaryVeryWhiteHex,
                  borderBottomWidth: 1,
                  borderBottomColor: '#F1F5F9',
                  elevation: 0,
                  shadowColor: 'transparent',
                },
                headerTintColor: COLORS.primaryOrangeHex,
                headerTitleStyle: {
                  fontSize: 18,
                  fontFamily: FONTFAMILY.poppins_semibold,
                  color: COLORS.primaryBlackHex,
                },
                headerShadowVisible: false,
              }}>

              {/* ── Main Tab Navigator ── */}
              <Stack.Screen
                name="MainTabs"
                options={{
                  headerShown: true,
                  header: () => (
                    <AppHeader
                      cartCount={cartCount}
                      wishlistCount={wishlistCount}
                      compareCount={compareCount}
                      onRefresh={refreshHeaderCounts}
                    />
                  ),
                }}>
                {() => (
                  <MainTabs
                    cartCount={cartCount}
                    wishlistCount={wishlistCount}
                    compareCount={compareCount}
                    onCartUpdate={refreshHeaderCounts}
                  />
                )}
              </Stack.Screen>

              {/* ── Product Detail ── */}
              <Stack.Screen
                name="ProductDetail"
                options={{
                  title: 'Product',
                  headerBackTitle: 'Back',
                }}>
                {() => <SellifyProductDetailScreen onCartUpdate={refreshHeaderCounts} />}
              </Stack.Screen>

              {/* ── Checkout ── */}
              <Stack.Screen
                name="Checkout"
                options={{ title: 'Checkout', headerBackTitle: 'Cart' }}
                component={SellifyCheckoutScreen}
              />

              {/* ── Orders ── */}
              <Stack.Screen
                name="Orders"
                options={{ title: 'My Orders', headerBackTitle: 'Back' }}
                component={SellifyOrdersScreen}
              />

              {/* ── Order Detail ── */}
              <Stack.Screen
                name="OrderDetail"
                options={{ title: 'Order Details', headerBackTitle: 'Orders' }}
                component={SellifyOrderDetailScreen}
              />

              {/* ── Compare ── */}
              <Stack.Screen
                name="Compare"
                options={{ title: 'Compare Products' }}
                component={CompareScreen}
              />

              {/* ── Auth ── */}
              <Stack.Screen
                name="Login"
                options={{ title: 'Sign In', headerBackTitle: 'Back' }}
                component={SellifyLoginScreen}
              />
              <Stack.Screen
                name="Register"
                options={{ title: 'Create Account', headerBackTitle: 'Back' }}
                component={SellifyRegisterScreen}
              />
            </Stack.Navigator>
          </NavigationContainer>
        </HeaderRefreshContext.Provider>
      </ToastProvider>
    </ErrorBoundary>
  );
}

export default function App() {
  const [fontsLoaded, fontError] = useFonts({
    'Poppins-Black': require('./src/assets/fonts/Poppins-Black.ttf'),
    'Poppins-Bold': require('./src/assets/fonts/Poppins-Bold.ttf'),
    'Poppins-ExtraBold': require('./src/assets/fonts/Poppins-ExtraBold.ttf'),
    'Poppins-ExtraLight': require('./src/assets/fonts/Poppins-ExtraLight.ttf'),
    'Poppins-Light': require('./src/assets/fonts/Poppins-Light.ttf'),
    'Poppins-Medium': require('./src/assets/fonts/Poppins-Medium.ttf'),
    'Poppins-Regular': require('./src/assets/fonts/Poppins-Regular.ttf'),
    'Poppins-SemiBold': require('./src/assets/fonts/Poppins-SemiBold.ttf'),
    'Poppins-Thin': require('./src/assets/fonts/Poppins-Thin.ttf'),
  });

  useEffect(() => {
    if (fontError) console.warn('Font loading error:', fontError);
  }, [fontError]);

  useEffect(() => {
    if (fontsLoaded || fontError) {
      SplashScreen.hideAsync();
    }
  }, [fontsLoaded, fontError]);

  if (!fontsLoaded && !fontError) {
    return null;
  }

  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <Provider store={store}>
        <PersistGate loading={null} persistor={persistor}>
          <SafeAreaProvider>
            <RootNavigator />
          </SafeAreaProvider>
        </PersistGate>
      </Provider>
    </GestureHandlerRootView>
  );
}

const loadingStyles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FFFFFF',
    justifyContent: 'center',
    alignItems: 'center',
  },
  title: {
    fontSize: 32,
    fontWeight: '700',
    color: '#D17842',
    marginBottom: 8,
  },
  sub: {
    fontSize: 16,
    color: '#AEAEAE',
  },
});
