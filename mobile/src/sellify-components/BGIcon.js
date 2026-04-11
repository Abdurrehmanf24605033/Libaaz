import React from 'react';
import { StyleSheet, View } from 'react-native';
import { SellifyIcon } from './SellifyIcon';

const BGIcon = ({ name, color, size, BGColor }) => (
  <View style={[styles.IconBG, { backgroundColor: BGColor }]}>
    <SellifyIcon name={name} color={color} size={size} />
  </View>
);

const styles = StyleSheet.create({
  IconBG: {
    height: 30,
    width: 30,
    justifyContent: 'center',
    alignItems: 'center',
    borderRadius: 8,
  },
});

export default BGIcon;
