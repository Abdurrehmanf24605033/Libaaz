import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { colors, spacing, fontSize } from '../theme';

export class ErrorBoundary extends React.Component {
  state = { hasError: false, error: null };

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    this.setState((s) => (s.error ? null : { error, errorInfo }));
  }

  render() {
    if (this.state.hasError) {
      const err = this.state.error;
      const msg = err?.message || (err && String(err)) || 'Unknown error';
      const stack = this.state.errorInfo?.componentStack || '';
      return (
        <View style={styles.container}>
          <Text style={styles.title}>Something went wrong</Text>
          <Text style={styles.msg} selectable>{msg}</Text>
          {stack ? <Text style={styles.stack} selectable numberOfLines={10}>{stack}</Text> : null}
          <TouchableOpacity
            style={styles.btn}
            onPress={() => this.setState({ hasError: false, error: null, errorInfo: null })}
          >
            <Text style={styles.btnText}>Try again</Text>
          </TouchableOpacity>
        </View>
      );
    }
    return this.props.children;
  }
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: spacing.lg,
    backgroundColor: colors.background,
  },
  title: { fontSize: fontSize.xl, fontWeight: '700', color: colors.text, marginBottom: spacing.sm },
  msg: { fontSize: fontSize.md, color: colors.textMuted, textAlign: 'center', marginBottom: spacing.sm },
  stack: { fontSize: 11, color: colors.textMuted, marginBottom: spacing.lg, maxHeight: 120 },
  btn: { backgroundColor: colors.primary, paddingVertical: spacing.sm, paddingHorizontal: spacing.lg, borderRadius: 8 },
  btnText: { color: '#fff', fontWeight: '600' },
});
