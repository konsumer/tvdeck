# tvdeck

Streaming services as Steam shortcuts, running in a real browser, for a
Steam Machine or Steam Deck used as a TV box.

```bash
tvdeck shortcuts sync     # one Steam entry per service
tvdeck launch Netflix     # or launch one directly
```

## Why a browser and not Android TV apps

Android TV apps require hardware-backed Widevine (**L1**). On a PC there is no
hardware trust zone to provide it, so those apps do not degrade — they fail.
YouTube TV, for instance, requests `use_hw_secure_codecs=1`, then a decoder
with `FEATURE_SecurePlayback`, finds none, and shows a spinner forever while
the app itself works fine.

Browser players negotiate. Given software Widevine (**L3**) they drop to a
lower resolution and play. Same DRM, opposite behaviour.

The cost is resolution: expect **720p**, not 4K. That is the honest trade —
720p that plays beats 4K that does not.

| Service | Expectation on Linux + Chrome |
| ------- | ----------------------------- |
| YouTube TV | works |
| Prime Video | works, ~720p |
| Max | works, ~720p |
| Netflix | works, capped 720p |
| Apple TV | usually works |
| Hulu | has historically blocked Linux; may need a user-agent override |

## Install

Get ssh installed or use konsole (in desktop mode)

```sh
curl -sSfL https://raw.githubusercontent.com/konsumer/tvdeck/main/install.sh | bash
```

## Requirements

**Google Chrome or Chromium with Widevine.** Steam's built-in browser has no
CDM and will not decrypt anything. Check with:

```bash
tvdeck doctor
```

which reports the browser it found, whether `libwidevinecdm.so` is present,
and where the profile lives.

## How it works

Each service is a dedicated Chrome window in app mode:

```
--app=https://tv.youtube.com --start-fullscreen --user-data-dir=<tvdeck profile>
```

`--app` means no tabs and no address bar, so it reads as a TV app. The profile
is separate from your desktop browser, so TV logins persist and stay out of the
way. Services live in `src/services.conf`, one line each — adding one is a data
change, not a code change.

## Controller / remote

These interfaces need very little. Bind per shortcut (Controller icon →
Edit Layout):

| Control | Key | Does |
| ------- | --- | ---- |
| D-pad / left stick | Arrow keys | navigate |
| A | Enter | select |
| B | Escape | back |
| X | Space | play / pause |

If your machine does HDMI-CEC, the TV remote's D-pad may already arrive as key
events, in which case no mapping is needed at all.

## Shortcuts are merged, not overwritten

Entries are tagged `tvdeck`. A sync replaces only those; anything you added by
hand is left alone, and `shortcuts.vdf` is backed up before the first write.
`tvdeck shortcuts remove` takes ours back out.
