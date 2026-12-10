// Service Worker for Browser Web Push Notifications
// Complies with standard Web Push Protocol (RFC 8030 / RFC 8292)

self.addEventListener('install', (event) => {
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(self.clients.claim());
});

self.addEventListener('push', (event) => {
  let data = {};
  if (event.data) {
    try {
      data = event.data.json();
    } catch (e) {
      data = { body: event.data.text() };
    }
  }

  const title = data.title || 'Mass Communication Alert';
  const options = {
    body: data.body || 'You have a new public awareness update.',
    icon: data.icon || '/vite.svg',
    badge: '/vite.svg',
    data: {
      url: data.url || '/dashboards',
      timestamp: Date.now(),
      extra: data.data || {}
    },
    vibrate: [100, 50, 100],
    requireInteraction: false
  };

  event.waitUntil(
    self.registration.showNotification(title, options)
  );
});

self.addEventListener('notificationclick', (event) => {
  event.notification.close();

  let targetUrl = (event.notification.data && event.notification.data.url) || '/dashboards';

  // Sanitize targetUrl: allow only relative URLs or URLs matching self.location.origin
  try {
    const parsed = new URL(targetUrl, self.location.origin);
    if (parsed.origin === self.location.origin) {
      targetUrl = parsed.pathname + parsed.search + parsed.hash;
    } else {
      targetUrl = '/dashboards';
    }
  } catch (err) {
    targetUrl = '/dashboards';
  }

  const fullUrl = new URL(targetUrl, self.location.origin).href;

  event.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((clientList) => {
      // If a tab is already open with this site, focus it and navigate
      for (const client of clientList) {
        if ('focus' in client) {
          if (client.url === fullUrl || client.url.startsWith(self.location.origin)) {
            client.focus();
            if ('navigate' in client) {
              return client.navigate(fullUrl);
            }
            return client;
          }
        }
      }
      // Otherwise open a new tab
      if (self.clients.openWindow) {
        return self.clients.openWindow(fullUrl);
      }
    })
  );
});
