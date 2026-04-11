import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';
import { Platform } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

const TOKEN_KEY = '@libaaz_token';
const CART_ID_KEY = '@libaaz_cart_id';

const API_HOST_OVERRIDE = null; // set to e.g. '192.168.0.104' for physical device only
const host = API_HOST_OVERRIDE || (Platform.OS === 'android' ? '10.0.2.2' : '127.0.0.1');
export const DJANGO_BASE = `http://${host}:8000`;
export const DJANGO_API = `${DJANGO_BASE}/api`;

/**
 * Build an absolute media URL from a Django media path.
 * Accepts both relative paths like "media/store/image.jpg" and full URLs.
 */
export const mediaUrl = (path) => {
  if (!path) return '';
  if (String(path).startsWith('http')) return path;
  const p = String(path).replace(/^\/+/, '');
  return `${DJANGO_BASE}/${p}`;
};

/**
 * Extract the first valid image URL from a Django product's images field.
 * Django returns images as a string path (not array).
 */
export const getProductImage = (product) => {
  if (!product) return '';
  if (product.images) return mediaUrl(product.images);
  return '';
};

export const libaazApi = createApi({
  reducerPath: 'libaazApi',
  keepUnusedDataFor: 300, // cache results for 5 minutes — avoids redundant refetches
  baseQuery: fetchBaseQuery({
    baseUrl: DJANGO_API,
    prepareHeaders: async (headers) => {
      headers.set('Content-Type', 'application/json');
      const token = await AsyncStorage.getItem(TOKEN_KEY);
      if (token) headers.set('Authorization', `Bearer ${token}`);
      let cartId = await AsyncStorage.getItem(CART_ID_KEY);
      if (!cartId) {
        cartId = 'mobile_' + Math.random().toString(36).slice(2) + Date.now();
        await AsyncStorage.setItem(CART_ID_KEY, cartId);
      }
      headers.set('X-Cart-Id', cartId);
      return headers;
    },
  }),
  tagTypes: ['Product', 'Cart', 'Wishlist', 'Order', 'Category'],
  endpoints: (builder) => ({

    // ─── Products ──────────────────────────────────────────────────────────
    getProducts: builder.query({
      query: (params = {}) => ({
        url: '/products/',
        params,
      }),
      providesTags: (result) =>
        result?.results
          ? [...result.results.map(({ id }) => ({ type: 'Product', id })), 'Product']
          : ['Product'],
    }),

    getFeaturedProducts: builder.query({
      query: () => '/products/featured/',
      providesTags: ['Product'],
    }),

    getShowcaseSections: builder.query({
      query: () => '/products/showcase/',
    }),

    getProduct: builder.query({
      query: (id) => `/products/${id}/`,
      providesTags: (result, error, id) => [{ type: 'Product', id }],
    }),

    // ─── Categories ────────────────────────────────────────────────────────
    getCategories: builder.query({
      query: () => '/categories/',
      providesTags: ['Category'],
    }),

    // ─── Cart ──────────────────────────────────────────────────────────────
    getCart: builder.query({
      query: () => '/cart/',
      providesTags: ['Cart'],
    }),

    addToCart: builder.mutation({
      query: ({ product_id, quantity = 1 }) => ({
        url: '/cart/add/',
        method: 'POST',
        body: { product_id, quantity },
      }),
      invalidatesTags: ['Cart'],
    }),

    updateCartItem: builder.mutation({
      query: ({ itemId, quantity }) => ({
        url: `/cart/${itemId}/`,
        method: 'PATCH',
        body: { quantity },
      }),
      invalidatesTags: ['Cart'],
    }),

    removeCartItem: builder.mutation({
      query: (itemId) => ({
        url: `/cart/${itemId}/`,
        method: 'DELETE',
      }),
      invalidatesTags: ['Cart'],
    }),

    // ─── Wishlist ──────────────────────────────────────────────────────────
    getWishlist: builder.query({
      query: () => '/wishlist/',
      providesTags: ['Wishlist'],
    }),

    addToWishlist: builder.mutation({
      query: (productId) => ({
        url: `/wishlist/${productId}/`,
        method: 'POST',
        body: {},
      }),
      invalidatesTags: ['Wishlist'],
    }),

    removeFromWishlist: builder.mutation({
      query: (productId) => ({
        url: `/wishlist/${productId}/`,
        method: 'DELETE',
      }),
      invalidatesTags: ['Wishlist'],
    }),

    // ─── Orders ────────────────────────────────────────────────────────────
    // Pass { email } for guest order lookup, or undefined for authenticated.
    getMyOrders: builder.query({
      query: (params) => ({
        url: '/orders/list/',
        params: params?.email ? { email: params.email } : {},
      }),
      providesTags: ['Order'],
    }),

    getOrder: builder.query({
      query: ({ id, email } = {}) => ({
        url: `/orders/${id}/`,
        params: email ? { email } : {},
      }),
      providesTags: (result, error, arg) => [{ type: 'Order', id: arg?.id ?? arg }],
    }),

    createOrder: builder.mutation({
      query: (payload) => ({
        url: '/orders/',
        method: 'POST',
        body: payload,
      }),
      invalidatesTags: ['Order', 'Cart'],
    }),

    // ─── Auth ──────────────────────────────────────────────────────────────
    login: builder.mutation({
      query: ({ email, password }) => ({
        url: '/auth/login/',
        method: 'POST',
        body: { email, password },
      }),
    }),

    register: builder.mutation({
      query: (payload) => ({
        url: '/auth/register/',
        method: 'POST',
        body: payload,
      }),
    }),

    // ─── Reviews ───────────────────────────────────────────────────────────
    getHomeReviews: builder.query({
      query: () => '/home/reviews/',
    }),

    getProductReviews: builder.query({
      query: (productId) => `/products/${productId}/reviews/`,
      providesTags: (result, error, productId) => [{ type: 'Product', id: `reviews-${productId}` }],
    }),

    submitReview: builder.mutation({
      query: ({ productId, ...body }) => ({
        url: `/products/${productId}/reviews/submit/`,
        method: 'POST',
        body,
      }),
      invalidatesTags: (result, error, { productId }) => [
        { type: 'Product', id: `reviews-${productId}` },
        { type: 'Product', id: productId },
      ],
    }),
  }),
});

export const {
  useGetProductsQuery,
  useGetFeaturedProductsQuery,
  useGetShowcaseSectionsQuery,
  useGetProductQuery,
  useGetCategoriesQuery,
  useGetCartQuery,
  useAddToCartMutation,
  useUpdateCartItemMutation,
  useRemoveCartItemMutation,
  useGetWishlistQuery,
  useAddToWishlistMutation,
  useRemoveFromWishlistMutation,
  useGetMyOrdersQuery,
  useGetOrderQuery,
  useCreateOrderMutation,
  useLoginMutation,
  useRegisterMutation,
  useGetHomeReviewsQuery,
  useGetProductReviewsQuery,
  useSubmitReviewMutation,
} = libaazApi;
