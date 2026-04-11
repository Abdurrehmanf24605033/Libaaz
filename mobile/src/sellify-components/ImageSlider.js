/**
 * Exact copy of Sellify's ImageSlider.tsx
 * Handles both single image string (Django) and array.
 */
import React from 'react';
import { View } from 'react-native';
import ImageSliderPackage from '@coder-shubh/react-native-image-slider';
import { mediaUrl } from '../store/services/libaazApi';

const FALLBACK = [
  'https://cdn.dribbble.com/userupload/10291270/file/original-4ac4a4375883adc4ce68959aaa6e4e68.png',
];

const ImageSlider = ({ imageList }) => {
  let images;
  if (Array.isArray(imageList) && imageList.length > 0) {
    images = imageList.map(img => mediaUrl(img));
  } else if (typeof imageList === 'string' && imageList) {
    images = [mediaUrl(imageList)];
  } else {
    images = FALLBACK;
  }

  return (
    <View style={{ position: 'relative', paddingBottom: 20 }}>
      <ImageSliderPackage
        testID="imageSlider_testID"
        images={images}
        imageHeight={290}
        dotSize={10}
        dotColor="silver"
        activeDotColor="blue"
        showNavigationButtons={false}
        showIndicatorDots={true}
        extrapolate="clamp"
        imageLabel={false}
        autoSlideInterval={50000}
        containerStyle={{ marginBottom: -7 }}
        radius={10}
      />
    </View>
  );
};

export default ImageSlider;
