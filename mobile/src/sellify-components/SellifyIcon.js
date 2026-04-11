import React from 'react';
import Ionicons from '@expo/vector-icons/Ionicons';

// Maps every Sellify/Lucide icon name used in the project to an Ionicons equivalent
const MAP = {
  // Navigation / Tab Bar
  House: 'home-outline',
  Home: 'home-outline',
  ShoppingCart: 'cart-outline',
  Cart: 'cart-outline',
  Heart: 'heart-outline',
  User: 'person-outline',
  Store: 'storefront-outline',
  // Search bar
  Search: 'search-outline',
  X: 'close-outline',
  // Cart item controls
  Plus: 'add-outline',
  Minus: 'remove-outline',
  // Product detail
  Star: 'star',
  ArrowLeft: 'arrow-back-outline',
  // Checkout / Order
  Truck: 'car-outline',
  MapPin: 'location-outline',
  CreditCard: 'card-outline',
  Package: 'cube-outline',
  PackageCheck: 'checkmark-circle-outline',
  PackageX: 'close-circle-outline',
  ShoppingBag: 'bag-outline',
  ChevronRight: 'chevron-forward-outline',
  // Status icons
  Clock: 'time-outline',
  CheckCircle: 'checkmark-circle-outline',
  CheckCircle2: 'checkmark-done-circle-outline',
  XCircle: 'close-circle-outline',
  AlertCircle: 'alert-circle-outline',
  // Auth
  Mail: 'mail-outline',
  Lock: 'lock-closed-outline',
  Eye: 'eye-outline',
  EyeOff: 'eye-off-outline',
  Phone: 'call-outline',
  LogOut: 'log-out-outline',
  // Account menu / Compare
  GitCompare: 'swap-horizontal-outline',
  ArrowsLeftRight: 'swap-horizontal-outline',
  Compare: 'swap-horizontal-outline',
  Settings: 'settings-outline',
  Bell: 'notifications-outline',
};

/**
 * Drop-in icon replacement using @expo/vector-icons (Ionicons).
 * Supports the `animate={{ color }}` pattern from Sellify — we just read color from it.
 */
export function SellifyIcon({ name, color, size = 20, style, animate }) {
  const resolvedColor = color ?? (animate && animate.color) ?? '#0C0F14';
  const iconName = MAP[name] ?? 'ellipse-outline';
  return <Ionicons name={iconName} size={size} color={resolvedColor} style={style} />;
}

export default SellifyIcon;
