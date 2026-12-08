# Moving Gloop from Electron to Chromium

Goal (from the user): smooth as butter, close to zero processing when idle or
behind a game, still looks good. Same features as the Electron Gloop (0.3.25,
private repo magicianed/gloop). The user's installed Gloop is only switched
over when the Chromium one is complete.

## What Chromium gives for free (Electron Gloop had to rebuild these in JS)
Tabs, tab groups, pinned tabs, tab search, omnibox, every Chrome shortcut and
right-click menu, bookmarks, history, downloads, password manager and autofill,
private windows and profiles, find, zoom, print, spellcheck, permissions,
DevTools, task manager, session restore, Web Store extensions (real, not
electron-chrome-extensions), video PiP and Document PiP, Memory Saver,
Energy Saver, tab freezing, intensive timer throttling.

## Base
Chromium + ungoogled-chromium's build fixes and privacy patches, minus
`gloop/exclude.txt` (keeps the Web Store, Google search, component updates
for Widevine and spellcheck, push notifications, download marking). No domain
substitution. MV2 stays available (ungoogled patch), so the real uBlock Origin
runs. Order: `gloop/series.py`.

## Where each Gloop feature goes
| Feature | Chromium home |
|---|---|
| Name, icon | `gloop/apply.py` (BRANDING, chromium.ico) |
| Ad blocking (uBO lists + scriptlets, YouTube) | bundled uBlock Origin (MV2) preinstalled |
| Pop-up / click-trap blocking | Chromium's own pop-up blocker + uBO + Gloop extension |
| Home page (cards, glass, search) | Gloop extension, new tab override |
| AI card on Google, AI Mode page, AI queue | Gloop extension (content script + pages) |
| Settings for Gloop features | Gloop extension page, linked from chrome://settings |
| Site compat (present as Edge/Firefox per site) | Gloop extension (declarativeNetRequest UA + content script) |
| YouTube Return Dislike | Gloop extension |
| PiP bubble on leaving a video tab | Chromium auto-PiP (kAutoPictureInPicture) + Gloop extension controls |
| Look: bubble tabs (40 px pills, no separators) | `gloop-bubble-tabs.patch` |
| Rounded window, square when snapped/maximized | Windows 11 does this for every window |
| Gloop colors, light/dark | browser color seed in initial_preferences (installer) |
| Run on the iGPU | per-app GPU preference written by the installer |
| Game mode, background trimming, EcoQoS | window occlusion (a game covering Gloop hides every tab) + EcoQoS for background processes (Chromium) + `apply.py` defaults: Memory Saver, tab freezing, memory purge, ad-frame throttling, no background mode |
| Import from Chrome/Edge/Firefox | Chromium's own importer (Firefox, Edge via bookmarks) |
| Updates | Gloop's own updater against gloop-releases |

## Loop
- `gloop-patchcheck` workflow: every patch applies (about 15 min).
- `build-x64`: full Windows build, about 30 hours in chained jobs.
- Gloop extension is developed and tested against a Chromium 158 build locally
  (no rebuild needed), then bundled.
