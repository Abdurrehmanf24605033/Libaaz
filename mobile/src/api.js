import axios from 'axios/dist/browser/axios.cjs';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { API_BASE } from './config';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

const CART_ID_KEY = '@libaaz_cart_id';
const TOKEN_KEY = '@libaaz_token';

let _token = null;
let _cartId = null;

export const setToken = (token) => {
  _token = token;
  if (token) AsyncStorage.setItem(TOKEN_KEY, token);
  else AsyncStorage.removeItem(TOKEN_KEY);
};

export const getToken = () => _token;

export const clearToken = () => {
  _token = null;
  AsyncStorage.removeItem(TOKEN_KEY);
};

/** Call once at app start to restore token and cart id */
export const initAuth = async () => {
  try {
    const [t, c] = await Promise.all([
      AsyncStorage.getItem(TOKEN_KEY),
      AsyncStorage.getItem(CART_ID_KEY),
    ]);
    if (t) _token = t;
    if (c) _cartId = c;
    else {
      _cartId = 'mobile_' + Math.random().toString(36).slice(2) + Date.now();
      await AsyncStorage.setItem(CART_ID_KEY, _cartId);
    }
  } catch (_) {
    _cartId = _cartId || 'mobile_' + Date.now();
  }
};

const getCartId = () => {
  if (!_cartId) _cartId = 'mobile_' + Date.now();
  return _cartId;
};

const getAuthHeaders = () => {
  const h = { 'X-Cart-Id': getCartId() };
  if (_token) h['Authorization'] = `Bearer ${_token}`;
  return h;
};

export const mediaUrl = (path) => {
  if (!path) return '';
  if (path.startsWith('http')) return path;
  const origin = API_BASE.replace(/\/api\/?$/, '');
  const p = String(path).replace(/^\/+/, '');
  if (p.startsWith('media/')) return origin + '/' + p;
  return origin + '/media/' + p;
};

export const login = async (email, password) => {
  const { data } = await api.post('/auth/login/', { email, password });
  if (data.access) setToken(data.access);
  return data;
};

export const register = async (payload) => {
  return api.post('/auth/register/', payload);
};

export const getProducts = async (params = {}) => {
  const { data } = await api.get('/products/', { params, headers: getAuthHeaders() });
  return data;
};

export const getFeaturedProducts = async () => {
  const { data } = await api.get('/products/featured/', { headers: getAuthHeaders() });
  return data;
};

export const getShowcaseSections = async () => {
  const { data } = await api.get('/products/showcase/', { headers: getAuthHeaders() });
  return data;
};

export const getHomeReviews = async () => {
  const { data } = await api.get('/home/reviews/', { headers: getAuthHeaders() });
  return data;
};

export const getProduct = async (id) => {
  const { data } = await api.get(`/products/${id}/`, { headers: getAuthHeaders() });
  return data;
};

export const getCategories = async () => {
  const { data } = await api.get('/categories/', { headers: getAuthHeaders() });
  return data;
};

export const getCart = async () => {
  const { data } = await api.get('/cart/', { headers: getAuthHeaders() });
  return data;
};

export const addToCart = async (productId, quantity = 1) => {
  const { data } = await api.post('/cart/add/', { product_id: productId, quantity }, { headers: getAuthHeaders() });
  return data;
};

export const updateCartItem = async (itemId, quantity) => {
  const { data } = await api.patch(`/cart/${itemId}/`, { quantity }, { headers: getAuthHeaders() });
  return data;
};

export const removeCartItem = async (itemId) => {
  await api.delete(`/cart/${itemId}/`, { headers: getAuthHeaders() });
};

export const getWishlist = async () => {
  const { data } = await api.get('/wishlist/', { headers: getAuthHeaders() });
  return data;
};

export const addToWishlist = async (productId) => {
  await api.post(`/wishlist/${productId}/`, {}, { headers: getAuthHeaders() });
};

export const removeFromWishlist = async (productId) => {
  await api.delete(`/wishlist/${productId}/`, { headers: getAuthHeaders() });
};

export const getCompare = async () => {
  const { data } = await api.get('/compare/', { headers: getAuthHeaders() });
  return data?.products ?? [];
};

export const addToCompare = async (productId) => {
  await api.post(`/compare/${productId}/`, {}, { headers: getAuthHeaders() });
};

export const removeFromCompare = async (productId) => {
  await api.delete(`/compare/${productId}/`, { headers: getAuthHeaders() });
};

export const getMyOrders = async () => {
  const { data } = await api.get('/orders/list/', { headers: getAuthHeaders() });
  return data;
};

export const getOrder = async (id) => {
  const { data } = await api.get(`/orders/${id}/`, { headers: getAuthHeaders() });
  return data;
};

export const createOrder = async (payload) => {
  const { data } = await api.post('/orders/', payload, { headers: getAuthHeaders() });
  return data;
};
