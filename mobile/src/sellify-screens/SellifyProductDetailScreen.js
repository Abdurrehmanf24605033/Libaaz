import React, { useState } from 'react';
import {
  ScrollView,
  StyleSheet,
  Text,
  View,
  TouchableOpacity,
  TextInput,
  Alert,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useNavigation, useRoute } from '@react-navigation/native';
import { COLORS, FONTFAMILY } from '../sellify-theme';
import ImageSlider from '../sellify-components/ImageSlider';
import PaymentFooter from '../sellify-components/PaymentFooter';
import { SellifyIcon } from '../sellify-components/SellifyIcon';
import {
  useGetProductQuery,
  useAddToCartMutation,
  useGetProductReviewsQuery,
  useSubmitReviewMutation,
} from '../store/services/libaazApi';

export default function SellifyProductDetailScreen({ onCartUpdate }) {
  const navigation = useNavigation();
  const route = useRoute();
  const productId = route.params?.id;

  const { data: productItem, isLoading } = useGetProductQuery(productId);
  const { data: reviews = [], refetch: refetchReviews } = useGetProductReviewsQuery(productId);
  const [addToCart] = useAddToCartMutation();
  const [submitReview, { isLoading: submitting }] = useSubmitReviewMutation();

  const [loading, setLoading] = useState(false);
  const [reviewName, setReviewName] = useState('');
  const [reviewEmail, setReviewEmail] = useState('');
  const [reviewSubject, setReviewSubject] = useState('');
  const [reviewText, setReviewText] = useState('');
  const [reviewRating, setReviewRating] = useState(5);
  const [showReviewForm, setShowReviewForm] = useState(false);

  if (isLoading || !productItem) {
    return (
      <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: COLORS.primaryWhiteHex }}>
        <ActivityIndicator size="large" color={COLORS.primaryOrangeHex} />
      </View>
    );
  }

  const handleAddToCart = async () => {
    setLoading(true);
    try {
      await addToCart({ product_id: productItem.id, quantity: 1 }).unwrap();
      if (onCartUpdate) onCartUpdate();
      navigation.navigate('Cart');
    } catch (e) {
      Alert.alert('Cart', 'Could not add to cart. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitReview = async () => {
    if (!reviewEmail.trim()) {
      Alert.alert('Review', 'Email is required to submit a review.');
      return;
    }
    if (!reviewName.trim()) {
      Alert.alert('Review', 'Your name is required.');
      return;
    }
    try {
      await submitReview({
        productId: productItem.id,
        reviewer_name: reviewName.trim(),
        reviewer_email: reviewEmail.trim(),
        subject: reviewSubject.trim(),
        review: reviewText.trim(),
        rating: reviewRating,
      }).unwrap();
      Alert.alert('Thank you!', 'Your review has been submitted.');
      setReviewName('');
      setReviewEmail('');
      setReviewSubject('');
      setReviewText('');
      setReviewRating(5);
      setShowReviewForm(false);
      refetchReviews();
    } catch (e) {
      Alert.alert('Error', 'Could not submit review. Please try again.');
    }
  };

  return (
    <SafeAreaView style={s.screen}>
      <ScrollView showsVerticalScrollIndicator={false} contentContainerStyle={s.scroll}>

        {/* Back button */}
        <TouchableOpacity style={s.backBtn} onPress={() => navigation.goBack()}>
          <SellifyIcon name="ArrowLeft" color={COLORS.primaryLightGreyHex} size={16} />
        </TouchableOpacity>

        {/* Image slider */}
        <ImageSlider imageList={productItem.images} />

        {/* Rating + Price row */}
        <View style={s.ratingRow}>
          <View style={s.ratingLeft}>
            <SellifyIcon name="Star" color={COLORS.primaryOrangeHex} size={16} />
            <Text style={s.ratingText}>{productItem.average_rating}</Text>
          </View>
          <Text style={s.priceLabel}>
            $ <Text style={s.priceValue}>{productItem.price}</Text>
          </Text>
        </View>

        {/* Product name */}
        <Text style={s.title}>{productItem.product_name}</Text>

        {/* Body */}
        <View style={s.body}>
          <Text style={s.sectionTitle}>Description</Text>
          <Text style={s.description}>{productItem.description}</Text>

          {/* Stock */}
          <View style={s.stockRow}>
            <Text style={s.sectionTitle}>
              {productItem.is_available ? '✓ In Stock' : '✗ Out of Stock'}
            </Text>
            {productItem.stock != null && (
              <Text style={s.stockCount}>{productItem.stock} left</Text>
            )}
          </View>

          {/* Reviews header */}
          <View style={s.reviewsHeader}>
            <Text style={s.sectionTitle}>Reviews ({reviews.length})</Text>
            <TouchableOpacity onPress={() => setShowReviewForm(!showReviewForm)}>
              <Text style={s.writeReviewBtn}>
                {showReviewForm ? 'Cancel' : 'Write a Review'}
              </Text>
            </TouchableOpacity>
          </View>

          {/* Review form */}
          {showReviewForm && (
            <View style={s.reviewForm}>
              <View style={s.starRow}>
                {[1, 2, 3, 4, 5].map(star => (
                  <TouchableOpacity key={star} onPress={() => setReviewRating(star)}>
                    <SellifyIcon
                      name="Star"
                      size={28}
                      color={star <= reviewRating ? COLORS.primaryOrangeHex : COLORS.secondaryLightGreyHex}
                    />
                  </TouchableOpacity>
                ))}
              </View>
              <TextInput style={s.input} placeholder="Your Name *" placeholderTextColor={COLORS.primaryLightGreyHex} value={reviewName} onChangeText={setReviewName} />
              <TextInput style={s.input} placeholder="Your Email *" placeholderTextColor={COLORS.primaryLightGreyHex} value={reviewEmail} onChangeText={setReviewEmail} keyboardType="email-address" autoCapitalize="none" />
              <TextInput style={s.input} placeholder="Subject" placeholderTextColor={COLORS.primaryLightGreyHex} value={reviewSubject} onChangeText={setReviewSubject} />
              <TextInput style={[s.input, s.textarea]} placeholder="Your Review" placeholderTextColor={COLORS.primaryLightGreyHex} value={reviewText} onChangeText={setReviewText} multiline numberOfLines={4} textAlignVertical="top" />
              <TouchableOpacity style={[s.submitBtn, { opacity: submitting ? 0.6 : 1 }]} onPress={handleSubmitReview} disabled={submitting}>
                <Text style={s.submitBtnText}>{submitting ? 'Submitting...' : 'Submit Review'}</Text>
              </TouchableOpacity>
            </View>
          )}

          {/* Reviews list */}
          {reviews.length === 0 ? (
            <Text style={s.noReviews}>No reviews yet. Be the first!</Text>
          ) : (
            reviews.map(r => (
              <View key={r.id} style={s.reviewCard}>
                <View style={s.reviewCardHeader}>
                  <Text style={s.reviewerName}>{r.reviewer_name || r.user_name || 'Anonymous'}</Text>
                  <View style={s.reviewStars}>
                    {[1, 2, 3, 4, 5].map(star => (
                      <SellifyIcon key={star} name="Star" size={12} color={star <= Math.round(r.rating) ? COLORS.primaryOrangeHex : COLORS.secondaryLightGreyHex} />
                    ))}
                  </View>
                </View>
                {!!r.subject && <Text style={s.reviewSubject}>{r.subject}</Text>}
                {!!r.review && <Text style={s.reviewText}>{r.review}</Text>}
              </View>
            ))
          )}
        </View>

        {/* Add to Cart */}
        <PaymentFooter
          loading={loading}
          price={String(productItem.price)}
          buttonTitle="Add to Cart"
          buttonPressHandler={handleAddToCart}
        />
      </ScrollView>
    </SafeAreaView>
  );
}

const s = StyleSheet.create({
  screen: { flex: 1, backgroundColor: COLORS.primaryWhiteHex },
  scroll: { flexGrow: 1 },
  backBtn: {
    marginTop: 18, padding: 12, position: 'absolute', zIndex: 1000,
    top: -5, left: 15, borderWidth: 2, borderColor: COLORS.primaryOrangeHex,
    borderRadius: 12, backgroundColor: COLORS.primaryWhiteHex,
  },
  ratingRow: {
    flexDirection: 'row', backgroundColor: 'rgba(12,15,20,0.03)',
    alignItems: 'center', justifyContent: 'space-around',
    paddingVertical: 15, borderBottomLeftRadius: 20, borderTopRightRadius: 20,
    marginHorizontal: 12,
  },
  ratingLeft: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  ratingText: { fontFamily: FONTFAMILY.poppins_medium, color: COLORS.primaryLightGreyHex, fontSize: 14 },
  priceLabel: { fontFamily: FONTFAMILY.poppins_semibold, color: COLORS.primaryOrangeHex, fontSize: 18 },
  priceValue: { color: COLORS.primaryBlackHex, fontSize: 24 },
  title: { fontFamily: FONTFAMILY.poppins_semibold, color: COLORS.primaryBlackHex, fontSize: 22, paddingHorizontal: 16, paddingTop: 8, paddingBottom: 4 },
  body: { padding: 20 },
  sectionTitle: { fontFamily: FONTFAMILY.poppins_semibold, fontSize: 16, color: COLORS.primaryBlackHex, marginBottom: 10 },
  description: { fontFamily: FONTFAMILY.poppins_regular, fontSize: 14, color: COLORS.primaryBlackHex, marginBottom: 30, letterSpacing: 0.5 },
  stockRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 20 },
  stockCount: { fontFamily: FONTFAMILY.poppins_regular, fontSize: 13, color: COLORS.primaryLightGreyHex },
  reviewsHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginTop: 10, marginBottom: 12 },
  writeReviewBtn: { fontFamily: FONTFAMILY.poppins_semibold, fontSize: 13, color: COLORS.primaryOrangeHex },
  reviewForm: { backgroundColor: COLORS.primaryVeryWhiteHex, borderRadius: 16, padding: 16, marginBottom: 16, gap: 10 },
  starRow: { flexDirection: 'row', gap: 6, marginBottom: 4 },
  input: { backgroundColor: '#F3F3F3', borderRadius: 12, paddingHorizontal: 14, paddingVertical: 10, fontFamily: FONTFAMILY.poppins_regular, fontSize: 14, color: COLORS.primaryBlackHex, borderWidth: 1, borderColor: '#E0E0E0' },
  textarea: { height: 100 },
  submitBtn: { backgroundColor: COLORS.primaryOrangeHex, borderRadius: 14, paddingVertical: 12, alignItems: 'center' },
  submitBtnText: { fontFamily: FONTFAMILY.poppins_semibold, fontSize: 15, color: COLORS.primaryVeryWhiteHex },
  noReviews: { fontFamily: FONTFAMILY.poppins_regular, fontSize: 14, color: COLORS.secondaryLightGreyHex, marginBottom: 12 },
  reviewCard: { backgroundColor: COLORS.primaryVeryWhiteHex, borderRadius: 14, padding: 14, marginBottom: 10, borderWidth: 1, borderColor: '#F0F0F0' },
  reviewCardHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 },
  reviewerName: { fontFamily: FONTFAMILY.poppins_semibold, fontSize: 14, color: COLORS.primaryBlackHex },
  reviewStars: { flexDirection: 'row', gap: 2 },
  reviewSubject: { fontFamily: FONTFAMILY.poppins_medium, fontSize: 13, color: COLORS.primaryDarkGreyHex, marginBottom: 4 },
  reviewText: { fontFamily: FONTFAMILY.poppins_regular, fontSize: 13, color: COLORS.primaryLightGreyHex, lineHeight: 20 },
});
