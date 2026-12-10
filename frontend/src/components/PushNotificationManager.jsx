import React, { useState, useEffect } from 'react';
import { Bell, CheckCircle2, AlertTriangle, XCircle, Send, Loader2, ShieldCheck, RefreshCw } from 'lucide-react';
import { pushNotificationService } from '../services/pushNotificationService';

export const PushNotificationManager = () => {
  const [isSupported, setIsSupported] = useState(true);
  const [permission, setPermission] = useState('default');
  const [isSubscribed, setIsSubscribed] = useState(false);
  const [activeCount, setActiveCount] = useState(0);
  const [isConfigured, setIsConfigured] = useState(true);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [message, setMessage] = useState(null); // { type: 'success' | 'error', text: '' }

  // Test form state
  const [testTitle, setTestTitle] = useState('Mass Communication Alert');
  const [testBody, setTestBody] = useState('This is a real Web Push test notification from the platform.');
  const [testUrl, setTestUrl] = useState('/dashboards');

  useEffect(() => {
    checkStatus();
  }, []);

  const checkStatus = async () => {
    setLoading(true);
    setMessage(null);

    const supported = pushNotificationService.isSupported();
    setIsSupported(supported);

    if (!supported) {
      setLoading(false);
      return;
    }

    const currentPerm = pushNotificationService.getPermission();
    setPermission(currentPerm);

    try {
      const serverStatus = await pushNotificationService.getServerStatus();
      setIsSubscribed(serverStatus.is_subscribed);
      setActiveCount(serverStatus.active_subscriptions);
      setIsConfigured(serverStatus.is_configured);
    } catch (err) {
      console.error('Failed to query push status:', err);
      // Fallback check browser directly
      try {
        const browserSub = await pushNotificationService.getBrowserSubscription();
        setIsSubscribed(!!browserSub);
      } catch (e) {
        setIsSubscribed(false);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleSubscribe = async () => {
    setActionLoading(true);
    setMessage(null);
    try {
      await pushNotificationService.subscribe();
      setMessage({
        type: 'success',
        text: 'Successfully enabled and registered browser push notifications!'
      });
      await checkStatus();
    } catch (err) {
      console.error('Subscription error:', err);
      const detail = err.response?.data?.detail || err.message || 'Failed to subscribe.';
      setMessage({
        type: 'error',
        text: detail
      });
      setPermission(pushNotificationService.getPermission());
    } finally {
      setActionLoading(false);
    }
  };

  const handleUnsubscribe = async () => {
    setActionLoading(true);
    setMessage(null);
    try {
      await pushNotificationService.unsubscribe();
      setMessage({
        type: 'success',
        text: 'Successfully disabled browser push notifications.'
      });
      await checkStatus();
    } catch (err) {
      console.error('Unsubscribe error:', err);
      setMessage({
        type: 'error',
        text: err.response?.data?.detail || err.message || 'Failed to unsubscribe.'
      });
    } finally {
      setActionLoading(false);
    }
  };

  const handleSendTest = async (e) => {
    e.preventDefault();
    setActionLoading(true);
    setMessage(null);
    try {
      const res = await pushNotificationService.sendTestNotification({
        title: testTitle,
        body: testBody,
        url: testUrl
      });
      setMessage({
        type: 'success',
        text: `Test push notification successfully sent! Check your operating system/browser notification center.`
      });
    } catch (err) {
      console.error('Test notification error:', err);
      const detail = err.response?.data?.detail || err.message || 'Failed to send test push notification.';
      setMessage({
        type: 'error',
        text: detail
      });
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm flex items-center justify-center gap-3 text-slate-500">
        <Loader2 className="w-5 h-5 animate-spin text-blue-600" />
        <span className="text-sm font-medium">Checking push notification status...</span>
      </div>
    );
  }

  return (
    <div className="bg-white border border-slate-200 shadow-sm rounded-3xl p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-2xl bg-blue-50 text-blue-600 border border-blue-100">
            <Bell className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-bold text-slate-900 text-base">Browser Push Notifications</h3>
            <p className="text-xs text-slate-500">
              Receive real-time awareness campaign broadcasts and system alerts on this browser.
            </p>
          </div>
        </div>

        <button
          onClick={checkStatus}
          disabled={actionLoading}
          className="self-start sm:self-center flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-slate-200 text-xs font-semibold text-slate-600 hover:bg-slate-50 transition-colors"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh Status</span>
        </button>
      </div>

      {/* Status Messages */}
      {message && (
        <div
          className={`p-4 rounded-2xl text-xs font-medium border flex items-start gap-2.5 ${
            message.type === 'success'
              ? 'bg-emerald-50 border-emerald-200 text-emerald-800'
              : 'bg-rose-50 border-rose-200 text-rose-800'
          }`}
        >
          {message.type === 'success' ? (
            <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5" />
          ) : (
            <AlertTriangle className="w-4 h-4 text-rose-600 flex-shrink-0 mt-0.5" />
          )}
          <span>{message.text}</span>
        </div>
      )}

      {/* Browser Support Check */}
      {!isSupported && (
        <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-amber-800 text-xs font-medium flex items-center gap-3">
          <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0" />
          <div>
            <p className="font-bold text-amber-900">Push Notifications Not Supported</p>
            <p>Your current browser or environment does not support Service Workers and the standard Web Push API.</p>
          </div>
        </div>
      )}

      {/* Permission Denied Alert */}
      {isSupported && permission === 'denied' && (
        <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 text-rose-800 text-xs font-medium flex items-start gap-3">
          <XCircle className="w-5 h-5 text-rose-600 flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-bold text-rose-900">Notification Permission Blocked</p>
            <p className="mt-1">
              Browser notifications have been denied in your browser settings. To receive push broadcasts, click the lock/settings icon in your browser address bar, change notification permission to "Allow", and reload this page.
            </p>
          </div>
        </div>
      )}

      {/* Server Configuration Warning */}
      {!isConfigured && (
        <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-amber-800 text-xs font-medium flex items-start gap-3">
          <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-bold text-amber-900">Server VAPID Keys Missing</p>
            <p className="mt-1">
              The backend does not have VAPID_PUBLIC_KEY and VAPID_PRIVATE_KEY configured in environment variables. Web push cannot be dispatched until keys are configured.
            </p>
          </div>
        </div>
      )}

      {/* Current Subscription Status Grid */}
      {isSupported && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200">
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block mb-1">
              Browser Permission
            </span>
            <div className="flex items-center gap-2">
              <span
                className={`w-2 h-2 rounded-full ${
                  permission === 'granted'
                    ? 'bg-emerald-500'
                    : permission === 'denied'
                    ? 'bg-rose-500'
                    : 'bg-amber-500'
                }`}
              />
              <span className="text-sm font-bold text-slate-800 capitalize">
                {permission === 'granted' ? 'Allowed' : permission === 'denied' ? 'Blocked' : 'Not Requested Yet'}
              </span>
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200">
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block mb-1">
              Subscription Status
            </span>
            <div className="flex items-center gap-2">
              <span
                className={`w-2 h-2 rounded-full ${
                  isSubscribed ? 'bg-emerald-500 animate-pulse' : 'bg-slate-400'
                }`}
              />
              <span className="text-sm font-bold text-slate-800">
                {isSubscribed ? 'Active (Subscribed)' : 'Inactive (Not Subscribed)'}
              </span>
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200">
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block mb-1">
              Active Registered Devices
            </span>
            <span className="text-sm font-bold text-slate-800">
              {activeCount} browser session{activeCount === 1 ? '' : 's'}
            </span>
          </div>
        </div>
      )}

      {/* Actions */}
      {isSupported && (
        <div className="pt-2 flex flex-wrap gap-3">
          {!isSubscribed ? (
            <button
              onClick={handleSubscribe}
              disabled={actionLoading || permission === 'denied'}
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-md shadow-blue-200 disabled:opacity-50 transition-all"
            >
              {actionLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Bell className="w-4 h-4" />}
              <span>Enable Browser Push Notifications</span>
            </button>
          ) : (
            <button
              onClick={handleUnsubscribe}
              disabled={actionLoading}
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 font-bold text-xs disabled:opacity-50 transition-all"
            >
              {actionLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <XCircle className="w-4 h-4" />}
              <span>Disable Notifications on this Device</span>
            </button>
          )}
        </div>
      )}

      {/* Test Notification Panel (visible when subscribed) */}
      {isSubscribed && (
        <form onSubmit={handleSendTest} className="mt-6 p-5 rounded-2xl bg-blue-50/50 border border-blue-200/60 space-y-4">
          <div className="flex items-center justify-between border-b border-blue-100 pb-3">
            <div className="flex items-center gap-2 text-blue-900 font-bold text-xs">
              <Send className="w-4 h-4 text-blue-600" />
              <span>Send Test Browser Notification to Myself</span>
            </div>
            <span className="text-[10px] font-semibold text-blue-600 bg-blue-100 px-2 py-0.5 rounded-full">
              Real VAPID Web Push
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-[11px] font-bold text-slate-700 uppercase mb-1">Title</label>
              <input
                type="text"
                required
                value={testTitle}
                onChange={(e) => setTestTitle(e.target.value)}
                className="w-full bg-white border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-800 focus:outline-none focus:border-blue-500"
              />
            </div>

            <div>
              <label className="block text-[11px] font-bold text-slate-700 uppercase mb-1">Click Destination URL</label>
              <input
                type="text"
                required
                value={testUrl}
                onChange={(e) => setTestUrl(e.target.value)}
                placeholder="/dashboards"
                className="w-full bg-white border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-800 focus:outline-none focus:border-blue-500"
              />
            </div>

            <div className="md:col-span-2">
              <label className="block text-[11px] font-bold text-slate-700 uppercase mb-1">Message Body</label>
              <textarea
                rows={2}
                required
                value={testBody}
                onChange={(e) => setTestBody(e.target.value)}
                className="w-full bg-white border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-800 focus:outline-none focus:border-blue-500"
              />
            </div>
          </div>

          <div className="flex justify-end pt-2">
            <button
              type="submit"
              disabled={actionLoading}
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-md shadow-blue-200 disabled:opacity-50 transition-all"
            >
              {actionLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
              <span>Send Live Test Notification</span>
            </button>
          </div>
        </form>
      )}
    </div>
  );
};
