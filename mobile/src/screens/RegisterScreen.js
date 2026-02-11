import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert, ScrollView, KeyboardAvoidingView, Platform } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { register } from '../api';
import { colors, spacing, fontSize } from '../theme';

export default function RegisterScreen() {
  const navigation = useNavigation();
  const [first_name, setFirst] = useState('');
  const [last_name, setLast] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleRegister = async () => {
    if (!first_name.trim() || !last_name.trim() || !email.trim() || !password) {
      Alert.alert('Error', 'Fill all fields.');
      return;
    }
    setLoading(true);
    try {
      await register({ first_name: first_name.trim(), last_name: last_name.trim(), email: email.trim().toLowerCase(), password });
      Alert.alert('Success', 'Account created. You can sign in now.');
      navigation.navigate('Login');
    } catch (e) {
      const msg = e.response?.data?.detail || (e.response?.data?.email && e.response.data.email[0]) || 'Registration failed.';
      Alert.alert('Error', typeof msg === 'object' ? JSON.stringify(msg) : msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <KeyboardAvoidingView style={styles.container} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView contentContainerStyle={styles.scroll}>
        <View style={styles.box}>
          <Text style={styles.title}>Create account</Text>
          <TextInput style={styles.input} placeholder="First name" value={first_name} onChangeText={setFirst} placeholderTextColor={colors.textMuted} />
          <TextInput style={styles.input} placeholder="Last name" value={last_name} onChangeText={setLast} placeholderTextColor={colors.textMuted} />
          <TextInput style={styles.input} placeholder="Email" value={email} onChangeText={setEmail} keyboardType="email-address" autoCapitalize="none" placeholderTextColor={colors.textMuted} />
          <TextInput style={styles.input} placeholder="Password" value={password} onChangeText={setPassword} secureTextEntry placeholderTextColor={colors.textMuted} />
          <TouchableOpacity style={[styles.btn, loading && styles.btnDisabled]} onPress={handleRegister} disabled={loading}>
            <Text style={styles.btnText}>{loading ? 'Creating...' : 'Register'}</Text>
          </TouchableOpacity>
          <TouchableOpacity onPress={() => navigation.navigate('Login')}>
            <Text style={styles.link}>Already have an account? Sign in</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  scroll: { flexGrow: 1, justifyContent: 'center', padding: spacing.lg, paddingVertical: spacing.xl },
  box: { maxWidth: 400, width: '100%', alignSelf: 'center' },
  title: { fontSize: 24, fontWeight: '700', color: colors.text, marginBottom: spacing.lg },
  input: { borderWidth: 1, borderColor: colors.border, borderRadius: 8, padding: spacing.md, marginBottom: spacing.md, fontSize: fontSize.lg },
  btn: { backgroundColor: colors.primary, paddingVertical: spacing.md, borderRadius: 8, alignItems: 'center', marginTop: spacing.sm, marginBottom: spacing.md },
  btnDisabled: { opacity: 0.7 },
  btnText: { color: '#fff', fontWeight: '600', fontSize: fontSize.lg },
  link: { color: colors.primary, textAlign: 'center', fontSize: fontSize.md },
});
