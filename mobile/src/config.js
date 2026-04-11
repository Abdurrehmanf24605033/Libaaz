// Android emulator reaches host machine via 10.0.2.2
// iOS simulator uses 127.0.0.1
// Physical device: set API_HOST_OVERRIDE to your computer's LAN IP shown in `ipconfig getifaddr en0`
import { Platform } from 'react-native';
const API_HOST_OVERRIDE = null; // set to e.g. '192.168.0.104' for physical device only
const host = API_HOST_OVERRIDE || (Platform.OS === 'android' ? '10.0.2.2' : '127.0.0.1');
export const API_BASE = `http://${host}:8000/api`;
