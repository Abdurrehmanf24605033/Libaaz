import React, { useEffect, useRef } from 'react';
import { View, Text, TouchableOpacity, StyleSheet, Animated, Dimensions } from 'react-native';
import Ionicons from '@expo/vector-icons/Ionicons';
import { colors, spacing, fontSize } from '../theme';

const TOAST_DURATION_MS = 5000;
const { width: SCREEN_WIDTH } = Dimensions.get('window');
const TOAST_WIDTH = SCREEN_WIDTH - spacing.md * 2;

const MESSAGES = {
  cart: { title: 'Success', message: 'Added to cart.' },
  wishlist: { title: 'Success', message: 'Added to wishlist.' },
  wishlist_remove: { title: 'Done', message: 'Removed from wishlist.' },
  compare: { title: 'Success', message: 'Added to compare.' },
  compare_remove: { title: 'Done', message: 'Removed from compare.' },
  error: { title: 'Error', message: 'Something went wrong. Try again.' },
};

export default function Toast({ visible, type = 'cart', onClose, onStopTimer }) {
  const slideAnim = useRef(new Animated.Value(SCREEN_WIDTH)).current;
  const progressAnim = useRef(new Animated.Value(1)).current;
  const stopRequested = useRef(false);
  const intervalRef = useRef(null);
  const timeoutRef = useRef(null);

  const { title, message } = MESSAGES[type] || MESSAGES.cart;

  useEffect(() => {
    if (!visible) {
      slideAnim.setValue(SCREEN_WIDTH);
      progressAnim.setValue(1);
      stopRequested.current = false;
      if (intervalRef.current) clearInterval(intervalRef.current);
      if (timeoutRef.current) clearTimeout(timeoutRef.current);
      return;
    }

    // Slide in from right
    Animated.spring(slideAnim, {
      toValue: 0,
      useNativeDriver: true,
      tension: 65,
      friction: 11,
    }).start();

    // Progress bar: full -> empty over TOAST_DURATION_MS (moving/depleting line)
    progressAnim.setValue(1);
    const start = Date.now();
    intervalRef.current = setInterval(() => {
      if (stopRequested.current) return;
      const elapsed = Date.now() - start;
      const remaining = Math.max(0, 1 - elapsed / TOAST_DURATION_MS);
      progressAnim.setValue(remaining);
      if (remaining <= 0) {
        if (intervalRef.current) clearInterval(intervalRef.current);
        onClose?.();
      }
    }, 50);

    timeoutRef.current = setTimeout(() => {
      if (intervalRef.current) clearInterval(intervalRef.current);
      if (!stopRequested.current) onClose?.();
    }, TOAST_DURATION_MS);

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
      if (timeoutRef.current) clearTimeout(timeoutRef.current);
    };
  }, [visible, type]);

  const handleStop = () => {
    stopRequested.current = true;
    if (intervalRef.current) clearInterval(intervalRef.current);
    if (timeoutRef.current) clearTimeout(timeoutRef.current);
    onStopTimer?.();
  };

  const handleClose = () => {
    stopRequested.current = true;
    Animated.timing(slideAnim, {
      toValue: SCREEN_WIDTH,
      duration: 200,
      useNativeDriver: true,
    }).start(() => onClose?.());
  };

  if (!visible) return null;

  return (
    <Animated.View
      style={[
        styles.toast,
        {
          transform: [{ translateX: slideAnim }],
        },
      ]}
    >
      <View style={styles.content}>
        <View style={styles.iconWrap}>
          <Ionicons name="checkmark" size={16} color="#fff" />
        </View>
        <View style={styles.textWrap}>
          <Text style={styles.title}>{title}</Text>
          <Text style={styles.message}>{message}</Text>
          <Text style={styles.hint}>
            <Text style={styles.hintLink} onPress={handleStop}>Click to stop</Text>
          </Text>
        </View>
        <TouchableOpacity onPress={handleClose} style={styles.closeBtn} hitSlop={{ top: 12, bottom: 12, left: 12, right: 12 }}>
          <Ionicons name="close" size={18} color={colors.textMuted} />
        </TouchableOpacity>
      </View>
      <Animated.View style={styles.progressTrack}>
        <Animated.View
          style={[
            styles.progressFill,
            {
              width: progressAnim.interpolate({
                inputRange: [0, 1],
                outputRange: [0, TOAST_WIDTH],
              }),
            },
          ]}
        />
      </Animated.View>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  toast: {
    position: 'absolute',
    top: spacing.lg + 40,
    right: spacing.md,
    left: spacing.md,
    backgroundColor: '#ffffff',
    borderRadius: 28,
    paddingVertical: 8,
    paddingHorizontal: 10,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 10,
    elevation: 8,
    zIndex: 9999,
  },
  content: { flexDirection: 'row', alignItems: 'center' },
  iconWrap: {
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: colors.primary,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 8,
  },
  textWrap: { flex: 1, minWidth: 0 },
  title: { fontSize: 13, fontWeight: '700', color: colors.text, marginBottom: 0 },
  message: { fontSize: 12, color: colors.text, marginBottom: 2 },
  hint: { fontSize: 10, color: colors.textMuted },
  hintLink: { fontWeight: '600', color: colors.primary },
  closeBtn: { padding: 4 },
  progressTrack: {
    position: 'absolute',
    left: 0,
    right: 0,
    bottom: 0,
    height: 2.5,
    backgroundColor: colors.border,
    borderBottomLeftRadius: 28,
    borderBottomRightRadius: 28,
    overflow: 'hidden',
  },
  progressFill: {
    position: 'absolute',
    left: 0,
    top: 0,
    bottom: 0,
    backgroundColor: colors.primary,
    borderBottomLeftRadius: 28,
  },
});
