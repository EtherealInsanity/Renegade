---
title: Progressive Web App Web Manifest Specification
tags:
  - configuration
  - pwa
  - manifest
  - mobile
  - standalone
---

# Progressive Web App Web Manifest Specification

The Progressive Web App (PWA) manifest (`website/manifest.webmanifest`) configures native mobile and desktop operating system integration for [[Home|Renegade Reader]]. Linked in the `<head>` of all HTML templates, it enables installation to home screens, defines high-resolution and maskable icon safe zones, sets theme brand colors, and provisions quick-launch shortcuts.

---

## 1. Full Web App Manifest Payload

```json
{
  "name": "Renegade Reader (仙逆)",
  "short_name": "Renegade",
  "description": "Renegade Immortal (仙逆) by Er Gen - Complete Web Novel Reader & Offline Library",
  "start_url": "/",
  "scope": "/",
  "display": "standalone",
  "orientation": "any",
  "background_color": "#0c0d12",
  "theme_color": "#0c0d12",
  "lang": "en",
  "dir": "ltr",
  "categories": ["books", "entertainment", "lifestyle"],
  "icons": [
    {
      "src": "/assets/icon-192.png",
      "sizes": "192x192",
      "type": "image/png",
      "purpose": "any"
    },
    {
      "src": "/assets/icon-512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "any"
    },
    {
      "src": "/assets/icon-512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "maskable"
    }
  ],
  "shortcuts": [
    {
      "name": "Continue Reading",
      "short_name": "Read",
      "description": "Open Renegade Immortal reader",
      "url": "/read/ch_1",
      "icons": [{ "src": "/assets/icon-192.png", "sizes": "192x192" }]
    },
    {
      "name": "Chapters Catalog",
      "short_name": "Chapters",
      "description": "View all 13 canonical volumes",
      "url": "/chapters",
      "icons": [{ "src": "/assets/icon-192.png", "sizes": "192x192" }]
    },
    {
      "name": "Offline Library",
      "short_name": "Offline",
      "description": "Download chapters for offline reading",
      "url": "/download",
      "icons": [{ "src": "/assets/icon-192.png", "sizes": "192x192" }]
    }
  ]
}
```

---

## 2. PWA Display Mode & Operating System Theming

- **`"display": "standalone"`**: Hides the browser's URL address bar, back/forward buttons, and tab chrome, presenting the reader as an authentic native app on iOS, Android, macOS, Windows, and Linux.
- **`"background_color": "#0c0d12"`**: Configures the initial splash screen background color while the browser loads cached assets, preventing jarring white flashes on OLED screens. Matches the default `slaughter` theme defined in [[Themes-and-Styling]].
- **`"theme_color": "#0c0d12"`**: Colors the mobile operating system status bar and multitasking app switcher.
- **`"orientation": "any"`**: Allows dynamic switching between portrait reading and landscape multi-column tablet orientations.

---

## 3. High-Resolution & Maskable App Icons

The manifest defines three distinct icon specifications (`manifest.webmanifest:14-33`):

```
+-----------------------------------------------------------------------------------+
|                        ICON RESOLUTION & PURPOSE MATRIX                           |
+-----------------------------------------------------------------------------------+
|  Target File           Dimensions    Purpose      Operating System Usage          |
|  -----------           ----------    -------      ----------------------          |
|  `/assets/icon-192.png` 192x192 px    `any`        Home screen icon & taskbar      |
|  `/assets/icon-512.png` 512x512 px    `any`        High-DPI splash screen          |
|  `/assets/icon-512.png` 512x512 px    `maskable`   Android Adaptive Icon safe zone |
+-----------------------------------------------------------------------------------+
```

### Maskable Icon Safe Zone
On Android devices with adaptive icon shapes (circles, squircles, teardrops), standard square icons are often cropped improperly. The `maskable` declaration indicates that the icon artwork adheres to the W3C safe zone (within the central 80% circle), ensuring that cultivation symbols and Chinese characters (`仙逆`) are never clipped.

---

## 4. App Shortcuts (Quick-Action Launcher)

Long-pressing or right-clicking the installed app icon reveals quick-action shortcuts directly into core areas of the platform:

```
+-----------------------------------------------------------------------------------+
|                            QUICK-ACTION APP SHORTCUTS                             |
+-----------------------------------------------------------------------------------+
|  Shortcut Name         Target URL         Description                             |
|  -------------         ----------         -----------                             |
|  Continue Reading      `/read/ch_1`       Instantly resume reading                |
|  Chapters Catalog      `/chapters`        Jump to 13 canonical volumes catalog    |
|  Offline Library       `/download`        Manage offline storage & EPUB download  |
+-----------------------------------------------------------------------------------+
```

---

## 5. Integration with Offline Storage Engine

When the application runs in installed standalone mode, the [[Offline-Storage-Manager]] (`website/assets/offline-sync.js`) detects the display mode:

```javascript
isStandalone: function () {
  return window.matchMedia('(display-mode: standalone)').matches ||
         window.navigator.standalone === true;
}
```

If standalone mode is confirmed and Data Saver is disabled, `OfflineManager` automatically triggers background library pre-caching, fulfilling the promise of an autonomous, zero-latency e-reader.

---

## 6. Connectivity & Cross-References

- **Parent MOC**: [[Configuration-MOC|Configuration Master Index]]
- **Service Worker Engine**: [[Service-Worker-PWA|Service Worker v26 & Caching Strategies]]
- **Offline Manager**: [[Offline-Storage-Manager|16-Worker Offline Download Manager]]
- **Theme Color Specifications**: [[Themes-and-Styling|13 Xianxia Themes & Styling]]
- **Vault Root**: [[Home|Vault Entry Point]]
