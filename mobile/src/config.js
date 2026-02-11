// Set API_HOST_OVERRIDE to your computer's LAN IP (e.g. '192.168.1.5') when testing on a physical device.
// Android emulator: 10.0.2.2  |  iOS simulator: 127.0.0.1
import { Platform } from 'react-native';
const API_HOST_OVERRIDE = null; // Use '192.168.0.101' (your LAN IP) for physical device
const host = API_HOST_OVERRIDE || (Platform.OS === 'android' ? '10.0.2.2' : '127.0.0.1');
export const API_BASE = `http://${host}:8000/api`;
