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
import { COLORS, FONTFAMILY } from '../sellify-theme';
import { SellifyIcon } from '../sellify-components/SellifyIcon';
import { useRegisterMutation } from '../store/services/libaazApi';

export default function SellifyRegisterScreen() {
  const navigation = useNavigation();
  const [register, { isLoading }] = useRegisterMutation();

  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  const handleRegister = async () => {
    const missing = [];
    if (!firstName.trim()) missing.push('First Name');
    if (!email.trim()) missing.push('Email');
    if (!password) missing.push('Password');
    if (missing.length) {
      Alert.alert('Missing fields', missing.join(', '));
      return;
    }
    try {
      await register({
        first_name: firstName.trim(),
        last_name: lastName.trim(),
        email: email.trim().toLowerCase(),
        phone_number: phone.trim(),
        username: username.trim() || email.split('@')[0],
        password,
      }).unwrap();
      Alert.alert(
        'Account Created!',
        'Your account has been created. Please sign in.',
        [{ text: 'Sign In', onPress: () => navigation.replace('Login') }]
      );
    } catch (e) {
      const msg = e?.data?.detail || (e?.data && JSON.stringify(e.data)) || 'Registration failed.';
      Alert.alert('Registration Failed', typeof msg === 'object' ? JSON.stringify(msg) : msg);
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
            <Text style={styles.WelcomeText}>Create Account</Text>
            <Text style={styles.SubText}>Join Libaaz — your fashion destination</Text>
          </MotiView>

          <MotiView
            from={{ opacity: 0, translateY: 20 }}
            animate={{ opacity: 1, translateY: 0 }}
            transition={{ type: 'spring', damping: 12, stiffness: 80, delay: 200 }}
            style={styles.FormContainer}>

            <View style={styles.RowInputs}>
              <View style={{ flex: 1 }}>
                <Text style={styles.Label}>First Name *</Text>
                <View style={styles.InputWrapper}>
                  <TextInput
                    style={styles.Input}
                    placeholder="First"
                    value={firstName}
                    onChangeText={setFirstName}
                    placeholderTextColor={COLORS.secondaryLightGreyHex}
                  />
                </View>
              </View>
              <View style={{ flex: 1 }}>
                <Text style={styles.Label}>Last Name</Text>
                <View style={styles.InputWrapper}>
                  <TextInput
                    style={styles.Input}
                    placeholder="Last"
                    value={lastName}
                    onChangeText={setLastName}
                    placeholderTextColor={COLORS.secondaryLightGreyHex}
                  />
                </View>
              </View>
            </View>

            <Text style={styles.Label}>Email Address *</Text>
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

            <Text style={styles.Label}>Phone Number</Text>
            <View style={styles.InputWrapper}>
              <SellifyIcon name="Phone" color={COLORS.secondaryLightGreyHex} size={18} />
              <TextInput
                style={styles.Input}
                placeholder="+1 234 567 8900"
                value={phone}
                onChangeText={setPhone}
                keyboardType="phone-pad"
                placeholderTextColor={COLORS.secondaryLightGreyHex}
              />
            </View>

            <Text style={styles.Label}>Username</Text>
            <View style={styles.InputWrapper}>
              <SellifyIcon name="User" color={COLORS.secondaryLightGreyHex} size={18} />
              <TextInput
                style={styles.Input}
                placeholder="Choose a username"
                value={username}
                onChangeText={setUsername}
                autoCapitalize="none"
                placeholderTextColor={COLORS.secondaryLightGreyHex}
              />
            </View>

            <Text style={styles.Label}>Password *</Text>
            <View style={styles.InputWrapper}>
              <SellifyIcon name="Lock" color={COLORS.secondaryLightGreyHex} size={18} />
              <TextInput
                style={styles.Input}
                placeholder="Create a strong password"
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
              style={[styles.RegisterBtn, isLoading && { opacity: 0.6 }]}
              onPress={handleRegister}
              disabled={isLoading}>
              {isLoading ? (
                <ActivityIndicator color={COLORS.primaryVeryWhiteHex} />
              ) : (
                <Text style={styles.RegisterBtnText}>Create Account</Text>
              )}
            </TouchableOpacity>

            <View style={styles.LoginRow}>
              <Text style={styles.LoginText}>Already have an account? </Text>
              <TouchableOpacity onPress={() => navigation.navigate('Login')}>
                <Text style={styles.LoginLink}>Sign In</Text>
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
  },
  HeaderContainer: {
    alignItems: 'center',
    marginBottom: 32,
    marginTop: 16,
  },
  WelcomeText: {
    fontFamily: FONTFAMILY.poppins_bold,
    fontSize: 28,
    color: COLORS.primaryBlackHex,
    marginBottom: 6,
  },
  SubText: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 14,
    color: COLORS.secondaryLightGreyHex,
  },
  FormContainer: {
    gap: 4,
  },
  RowInputs: {
    flexDirection: 'row',
    gap: 12,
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
    gap: 10,
    borderWidth: 1.5,
    borderColor: '#E5E7EB',
    borderRadius: 14,
    paddingHorizontal: 14,
    paddingVertical: 2,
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
  RegisterBtn: {
    backgroundColor: COLORS.primaryOrangeHex,
    paddingVertical: 18,
    borderRadius: 16,
    alignItems: 'center',
    justifyContent: 'center',
    marginTop: 16,
    marginBottom: 12,
  },
  RegisterBtnText: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 18,
    color: COLORS.primaryVeryWhiteHex,
  },
  LoginRow: {
    flexDirection: 'row',
    justifyContent: 'center',
    marginTop: 8,
  },
  LoginText: {
    fontFamily: FONTFAMILY.poppins_regular,
    fontSize: 14,
    color: COLORS.secondaryLightGreyHex,
  },
  LoginLink: {
    fontFamily: FONTFAMILY.poppins_semibold,
    fontSize: 14,
    color: COLORS.primaryOrangeHex,
  },
});
