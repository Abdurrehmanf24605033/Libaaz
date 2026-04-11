import React from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useNavigation } from '@react-navigation/native';
import { MotiView } from 'moti';
import { useDispatch, useSelector } from 'react-redux';
import { COLORS, FONTFAMILY } from '../sellify-theme';
import { SellifyIcon } from '../sellify-components/SellifyIcon';
import { logout } from '../store/features/authSlice';

const MenuItem = ({ icon, label, onPress, danger = false }) => (
  <TouchableOpacity style={styles.MenuItem} onPress={onPress}>
    <View style={[styles.MenuIconWrap, danger && { backgroundColor: '#FEF2F2' }]}>
      <SellifyIcon name={icon} color={danger ? '#DC2626' : COLORS.primaryOrangeHex} size={20} />
    </View>
    <Text style={[styles.MenuLabel, danger && { color: '#DC2626' }]}>{label}</Text>
    {!danger && <SellifyIcon name="ChevronRight" color={COLORS.secondaryLightGreyHex} size={16} />}
  </TouchableOpacity>
);

export default function SellifyAccountScreen() {
  const navigation = useNavigation();
  const dispatch = useDispatch();
  const auth = useSelector((state) => state.auth);
  const isAuthenticated = auth?.isAuthenticated;
  const user = auth?.user;

  const handleLogout = () => {
    dispatch(logout());
  };

  return (
    <SafeAreaView style={styles.ScreenContainer} edges={['left', 'right', 'bottom']}>
      <ScrollView showsVerticalScrollIndicator={false} contentContainerStyle={styles.ScrollContent}>

        {/* Profile Header */}
        <MotiView
          from={{ opacity: 0, translateY: -10 }}
          animate={{ opacity: 1, translateY: 0 }}
          transition={{ type: 'spring', damping: 12 }}
          style={styles.ProfileHeader}>
          <View style={styles.AvatarContainer}>
            <SellifyIcon name="User" color={COLORS.primaryVeryWhiteHex} size={40} />
          </View>
          {isAuthenticated && user ? (
            <>
              <Text style={styles.ProfileName}>{user.first_name} {user.last_name}</Text>
              <Text style={styles.ProfileEmail}>{user.email}</Text>
            </>
          ) : (
            <>
              <Text style={styles.ProfileName}>Guest User</Text>
              <Text style={styles.ProfileEmail}>Sign in to access your account</Text>
            </>
          )}
        </MotiView>

        {/* Auth Buttons for Guests */}
        {!isAuthenticated && (
          <MotiView
            from={{ opacity: 0, translateY: 10 }}
            animate={{ opacity: 1, translateY: 0 }}
            transition={{ type: 'spring', damping: 12, delay: 100 }}
            style={styles.AuthButtons}>
            <TouchableOpacity
              style={styles.SignInBtn}
              onPress={() => navigation.navigate('Login')}>
              <Text style={styles.SignInBtnText}>Sign In</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={styles.SignUpBtn}
              onPress={() => navigation.navigate('Register')}>
              <Text style={styles.SignUpBtnText}>Create Account</Text>
            </TouchableOpacity>
          </MotiView>
        )}

        {/* Menu Items */}
        <MotiView
          from={{ opacity: 0, translateY: 10 }}
          animate={{ opacity: 1, translateY: 0 }}
          transition={{ type: 'spring', damping: 12, delay: 200 }}
          style={styles.MenuCard}>
          <Text style={styles.MenuSectionTitle}>Shopping</Text>
          <MenuItem icon="ShoppingBag" label="My Orders" onPress={() => navigation.navigate('Orders')} />
          <MenuItem icon="Heart" label="Wishlist" onPress={() => navigation.navigate('Wishlist')} />
          <MenuItem icon="GitCompare" label="Compare Products" onPress={() => navigation.navigate('Compare')} />
          <MenuItem icon="ShoppingCart" label="My Cart" onPress={() => navigation.navigate('Cart')} />
        </MotiView>

        <MotiView
          from={{ opacity: 0, translateY: 10 }}
          animate={{ opacity: 1, translateY: 0 }}
          transition={{ type: 'spring', damping: 12, delay: 300 }}
          style={styles.MenuCard}>
          <Text style={styles.MenuSectionTitle}>Account</Text>
          {isAuthenticated && (
            <MenuItem icon="LogOut" label="Sign Out" onPress={handleLogout} danger />
          )}
        </MotiView>

        {/* App Info */}
        <Text style={styles.AppInfo}>Libaaz • Fashion for Everyone</Text>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  ScreenContainer: {
    flex: 1,
    backgroundColor: COLORS.primaryVeryWhiteHex,
  },
  ScrollContent: {
    padding: 20,
    gap: 16,
  },
  ProfileHeader: {
    alignItems: 'center',
    paddingVertical: 24,
    gap: 8,
  },
  AvatarContainer: {
    width: 90,
    height: 90,
    borderRadius: 45,
    backgroundColor: COLORS.primaryOrangeHex,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 8,
  },
  ProfileName: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 22,
    color: COLORS.primaryBlackHex,
  },
  ProfileEmail: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 14,
    color: COLORS.secondaryLightGreyHex,
  },
  AuthButtons: {
    gap: 12,
  },
  SignInBtn: {
    backgroundColor: COLORS.primaryOrangeHex,
    paddingVertical: 16,
    borderRadius: 16,
    alignItems: 'center',
  },
  SignInBtnText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 16,
    color: COLORS.primaryVeryWhiteHex,
  },
  SignUpBtn: {
    borderWidth: 1.5,
    borderColor: COLORS.primaryOrangeHex,
    paddingVertical: 14,
    borderRadius: 16,
    alignItems: 'center',
  },
  SignUpBtnText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 16,
    color: COLORS.primaryOrangeHex,
  },
  MenuCard: {
    backgroundColor: COLORS.primaryWhiteHex,
    borderRadius: 20,
    padding: 16,
    borderWidth: 1,
    borderColor: '#E5E7EB',
    gap: 4,
  },
  MenuSectionTitle: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 13,
    color: COLORS.secondaryLightGreyHex,
    marginBottom: 8,
    textTransform: 'uppercase',
    letterSpacing: 0.5,
  },
  MenuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 14,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#F3F4F6',
  },
  MenuIconWrap: {
    width: 40,
    height: 40,
    borderRadius: 12,
    backgroundColor: '#FFF7ED',
    justifyContent: 'center',
    alignItems: 'center',
  },
  MenuLabel: {
    flex: 1,
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 15,
    color: COLORS.primaryBlackHex,
  },
  AppInfo: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 12,
    color: COLORS.secondaryLightGreyHex,
    textAlign: 'center',
    marginTop: 8,
    marginBottom: 20,
  },
});
