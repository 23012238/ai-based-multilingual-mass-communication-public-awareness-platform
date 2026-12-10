import apiClient from './apiClient';

/**
 * Utility to convert base64url string to Uint8Array required by PushManager
 */
function urlBase64ToUint8Array(base64String) {
  const padding = '='.repeat((4 - (base64String.length % 4)) % 4);
  const base64 = (base64String + padding)
    .replace(/-/g, '+')
    .replace(/_/g, '/');

  const rawData = window.atob(base64);
  const outputArray = new Uint8Array(rawData.length);

  for (let i = 0; i < rawData.length; ++i) {
    outputArray[i] = rawData.charCodeAt(i);
  }
  return outputArray;
}

export const pushNotificationService = {
  /**
   * Check whether the current browser supports Service Workers and Web Push
   */
  isSupported() {
    return (
      typeof window !== 'undefined' &&
      'serviceWorker' in navigator &&
      'PushManager' in window &&
      'Notification' in window
    );
  },

  /**
   * Get the current browser notification permission
   * Returns: 'granted' | 'denied' | 'default' | 'unsupported'
   */
  getPermission() {
    if (!this.isSupported()) return 'unsupported';
    return Notification.permission;
  },

  /**
   * Register the service worker without requesting push permission
   */
  async registerServiceWorker() {
    if (!this.isSupported()) return null;
    try {
      const registration = await navigator.serviceWorker.register('/sw.js', { scope: '/' });
      await navigator.serviceWorker.ready;
      return registration;
    } catch (error) {
      console.error('Service worker registration failed:', error);
      throw error;
    }
  },

  /**
   * Get public VAPID key and configuration status from backend
   */
  async getVapidPublicKey() {
    const response = await apiClient.get('/push/vapid-public-key');
    return response.data;
  },

  /**
   * Get server subscription status for the current user
   */
  async getServerStatus() {
    const response = await apiClient.get('/push/status');
    return response.data;
  },

  /**
   * Check if the browser currently holds an active push subscription
   */
  async getBrowserSubscription() {
    if (!this.isSupported()) return null;
    const registration = await this.registerServiceWorker();
    if (!registration) return null;
    return await registration.pushManager.getSubscription();
  },

  /**
   * Subscribe the current browser to Web Push notifications.
   * MUST only be called after explicit user interaction.
   */
  async subscribe() {
    if (!this.isSupported()) {
      throw new Error('Push notifications are not supported in this browser.');
    }

    // Step 1: Explicitly request permission
    const permission = await Notification.requestPermission();
    if (permission === 'denied') {
      throw new Error('Notification permission was denied. Please allow notifications in browser settings.');
    }
    if (permission !== 'granted') {
      throw new Error('Notification permission was not granted.');
    }

    // Step 2: Fetch VAPID public key from backend
    const vapidInfo = await this.getVapidPublicKey();
    if (!vapidInfo.isConfigured || !vapidInfo.publicKey) {
      throw new Error('Push notifications are not configured on the server (missing VAPID keys).');
    }

    // Step 3: Register Service Worker and subscribe via PushManager
    const registration = await this.registerServiceWorker();
    if (!registration) {
      throw new Error('Could not initialize service worker.');
    }

    let subscription = await registration.pushManager.getSubscription();
    if (!subscription) {
      const convertedKey = urlBase64ToUint8Array(vapidInfo.publicKey);
      subscription = await registration.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: convertedKey
      });
    }

    // Step 4: Transmit subscription credentials to backend
    const subJson = subscription.toJSON();
    const payload = {
      endpoint: subscription.endpoint,
      keys: {
        p256dh: subJson.keys?.p256dh || '',
        auth: subJson.keys?.auth || ''
      },
      user_agent: navigator.userAgent
    };

    const response = await apiClient.post('/push/subscribe', payload);
    return response.data;
  },

  /**
   * Unsubscribe from browser Web Push and notify backend
   */
  async unsubscribe() {
    if (!this.isSupported()) return;

    try {
      const registration = await navigator.serviceWorker.ready;
      const subscription = await registration.pushManager.getSubscription();
      if (subscription) {
        await subscription.unsubscribe();
      }
    } catch (e) {
      console.warn('Browser unsubscription warning:', e);
    }

    const response = await apiClient.post('/push/unsubscribe');
    return response.data;
  },

  /**
   * Request backend to trigger a real test push notification to this user
   */
  async sendTestNotification(params = {}) {
    const response = await apiClient.post('/push/test', params);
    return response.data;
  }
};
