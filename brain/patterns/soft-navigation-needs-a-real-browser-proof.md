---
name: soft-navigation-needs-a-real-browser-proof
description: curl and headless screenshots do full page loads, so they can't prove behaviour that only happens on client-side (soft) navigation; drive a real click over CDP
metadata:
  type: pattern
---

Anything that changes on a client-side route change (a language switch, a
filter, a tab) must be proven by clicking it in a real browser, not by fetching
the target URL. A full load re-renders every layout; a soft navigation
re-renders only the segments that changed.

**Why:** 2026-12-21, side project (Next app router + an i18n library). The
language switch was "verified" by curling `/` and `/en`: both had the right
`<html lang>`. The background reviewer then showed `lang` sits in the root
layout above the `[locale]` segment, so after a click it stayed on the old
language (wrong screen-reader voice; `html[lang]` CSS stuck). Fixed with a tiny
client component that sets `document.documentElement.lang`; proven only once a
CDP script clicked the switch and read `lang`, path and `h1` afterwards.
Side gotcha: `chrome --headless --virtual-time-budget --dump-dom` with an
iframe harness clicked before the dev server had compiled the target route, so
nothing navigated; a CDP script with real waits (load 9 s, click, 9 s) worked.

**How to apply:** for any client-side navigation feature, name the proof as
"click X in a real browser, then assert Y on the live DOM". Keep a small CDP
script (`--remote-debugging-port`, `Runtime.evaluate`) rather than relying on
`--dump-dom`. In layouts, put per-route document attributes (lang, theme)
where a soft navigation re-renders them, or sync them from a client effect.

**Signal:** a feature whose effect appears after a click without a reload;
proof so far is curl or a screenshot of a URL.
**Next time:** add one CDP click-and-assert to the proof before calling it done.
