import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useNavigation } from '@react-navigation/native';
import { MotiView } from 'moti';
import { useDispatch } from 'react-redux';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { COLORS, FONTFAMILY } from '../sellify-theme';
import { SellifyIcon } from '../sellify-components/SellifyIcon';
import { useLoginMutation } from '../store/services/libaazApi';
import { setCredentials } from '../store/features/authSlice';

const TOKEN_KEY = '@libaaz_token';

export default function SellifyLoginScreen() {
  const navigation = useNavigation();
  const dispatch = useDispatch();
  const [login, { isLoading }] = useLoginMutation();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  const handleLogin = async () => {
    if (!email.trim() || !password) {
      Alert.alert('Missing fields', 'Please enter your email and password.');
      return;
    }
    try {
      const result = await login({ email: email.trim().toLowerCase(), password }).unwrap();
      if (result.access) {
        await AsyncStorage.setItem(TOKEN_KEY, result.access);
        dispatch(setCredentials({ token: result.access, user: result.user || null }));
        navigation.replace('MainTabs');
      }
    } catch (e) {
      const msg = e?.data?.detail || 'Login failed. Check your credentials.';
      Alert.alert('Login Failed', msg);
    }
  };

  return (
    <SafeAreaView style={styles.ScreenContainer} edges={['left', 'right', 'bottom']}>
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={{ flex: 1 }}>
        <ScrollView contentContainerStyle={styles.ScrollContent} keyboardShouldPersistTaps="handled">

          <MotiView
            from={{ opacity: 0, translateY: -20 }}
            animate={{ opacity: 1, translateY: 0 }}
            transition={{ type: 'spring', damping: 12, stiffness: 100 }}
            style={styles.HeaderContainer}>
            <Text style={styles.WelcomeText}>Welcome back</Text>
            <Text style={styles.SubText}>Sign in to your Libaaz account</Text>
          </MotiView>

          <MotiView
            from={{ opacity: 0, translateY: 20 }}
            animate={{ opacity: 1, translateY: 0 }}
            transition={{ type: 'spring', damping: 12, stiffness: 80, delay: 200 }}
            style={styles.FormContainer}>

            <Text style={styles.Label}>Email Address</Text>
            <View style={styles.InputWrapper}>
              <SellifyIcon name="Mail" color={COLORS.secondaryLightGreyHex} size={18} />
              <TextInput
                style={styles.Input}
                placeholder="your@email.com"
                value={email}
                onChangeText={setEmail}
                keyboardType="email-address"
                autoCapitalize="none"
                placeholderTextColor={COLORS.secondaryLightGreyHex}
              />
            </View>

            <Text style={styles.Label}>Password</Text>
            <View style={styles.InputWrapper}>
              <SellifyIcon name="Lock" color={COLORS.secondaryLightGreyHex} size={18} />
              <TextInput
                style={styles.Input}
                placeholder="Your password"
                value={password}
                onChangeText={setPassword}
                secureTextEntry={!showPassword}
                placeholderTextColor={COLORS.secondaryLightGreyHex}
              />
              <TouchableOpacity onPress={() => setShowPassword(p => !p)}>
                <SellifyIcon
                  name={showPassword ? 'EyeOff' : 'Eye'}
                  color={COLORS.secondaryLightGreyHex}
                  size={18}
                />
              </TouchableOpacity>
            </View>

            <TouchableOpacity
              style={[styles.LoginBtn, isLoading && { opacity: 0.6 }]}
              onPress={handleLogin}
              disabled={isLoading}>
              {isLoading ? (
                <ActivityIndicator color={COLORS.primaryVeryWhiteHex} />
              ) : (
                <Text style={styles.LoginBtnText}>Sign In</Text>
              )}
            </TouchableOpacity>

            <View style={styles.DividerRow}>
              <View style={styles.Divider} />
              <Text style={styles.DividerText}>or</Text>
              <View style={styles.Divider} />
            </View>

            <TouchableOpacity
              style={styles.GuestBtn}
              onPress={() => navigation.replace('MainTabs')}>
              <Text style={styles.GuestBtnText}>Continue as Guest</Text>
            </TouchableOpacity>

            <View style={styles.RegisterRow}>
              <Text style={styles.RegisterText}>Don't have an account? </Text>
              <TouchableOpacity onPress={() => navigation.navigate('Register')}>
                <Text style={styles.RegisterLink}>Sign Up</Text>
              </TouchableOpacity>
            </View>
          </MotiView>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  ScreenContainer: {
    flex: 1,
    backgroundColor: COLORS.primaryVeryWhiteHex,
  },
  ScrollContent: {
    flexGrow: 1,
    padding: 24,
    justifyContent: 'center',
  },
  HeaderContainer: {
    alignItems: 'center',
    marginBottom: 40,
    marginTop: 20,
  },
  WelcomeText: {
    fontFamily: FONTFAMILY.poppins_bold,
    fontSize: 30,
    color: COLORS.primaryBlackHex,
    marginBottom: 8,
  },
  SubText: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 15,
    color: COLORS.secondaryLightGreyHex,
  },
  FormContainer: {
    gap: 4,
  },
  Label: {
    fontFamily: FONTFAMILY.poppins_medium,
    fontSize: 14,
    color: COLORS.primaryBlackHex,
    marginBottom: 6,
    marginTop: 8,
  },
  InputWrapper: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    borderWidth: 1.5,
    borderColor: '#E5E7EB',
    borderRadius: 14,
    paddingHorizontal: 14,
    paddingVertical: 4,
    backgroundColor: COLORS.primaryWhiteHex,
    marginBottom: 4,
  },
  Input: {
    flex: 1,
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 14,
    color: COLORS.primaryBlackHex,
    paddingVertical: 12,
  },
  LoginBtn: {
    backgroundColor: COLORS.primaryOrangeHex,
    paddingVertical: 18,
    borderRadius: 16,
    alignItems: 'center',
    justifyContent: 'center',
    marginTop: 16,
    marginBottom: 16,
  },
  LoginBtnText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: COLORS.primaryVeryWhiteHex,
  },
  DividerRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    marginVertical: 8,
  },
  Divider: {
    flex: 1,
    height: 1,
    backgroundColor: '#E5E7EB',
  },
  DividerText: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 13,
    color: COLORS.secondaryLightGreyHex,
  },
  GuestBtn: {
    borderWidth: 1.5,
    borderColor: COLORS.primaryOrangeHex,
    paddingVertical: 14,
    borderRadius: 16,
    alignItems: 'center',
  },
  GuestBtnText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 15,
    color: COLORS.primaryOrangeHex,
  },
  RegisterRow: {
    flexDirection: 'row',
    justifyContent: 'center',
    marginTop: 20,
  },
  RegisterText: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 14,
    color: COLORS.secondaryLightGreyHex,
  },
  RegisterLink: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 14,
    color: COLORS.primaryOrangeHex,
  },
});
