---
name: cdn-offload-keeps-script-read-assets-on-origin
description: "Moving a legacy app's static assets to a CDN on a second domain: only assets the browser fetches as plain tags/navigations move cleanly; anything JS reads cross-origin (fetch/XHR/$.get) or that the browser treats as cross-origin (fonts) breaks unless it stays on the origin or gets an explicit CORS policy."
metadata:
  type: reference
---

**In short:** when you cut a site's egress cost by rewriting asset URLs to a CDN on a
*different* domain, the move is not uniform. Classify every asset by how the browser
fetches it, and keep on the origin (or explicitly allow) the ones that cross-origin
rules would break.

**Why:** 2026-12-27, a legacy PHP shop offloaded images, then CSS/fonts/icons to a CDN
on a second domain to cut ~$70/day of bandwidth. Three traps, each a silently broken
page, not an error:
- A theme script read logo/payment icons with jQuery `$.get(src)` to inline the SVG.
  Same-origin only — once the URL pointed at the CDN domain the read failed and the
  logo vanished. Fix: leave anything JS fetches by URL on the origin.
- Fonts referenced from CSS `url()` are fetched with CORS even for a plain `<link>`
  stylesheet. Without `Access-Control-Allow-Origin` on the bucket the glyphs fall back
  to a system font. Fix: add a CORS policy (`GET`/`HEAD`, the site's origins) before
  turning fonts on, and verify the header per-file.
- CSS lives on both domains during rollout; relative `url()` inside a CDN-served CSS
  resolves against the CDN, so its images/fonts must also be on the CDN.

**How to apply:**
- Bucket each asset: plain tag/navigation (`<img>`, `<link>`, `<video>`, CSS `url()` for
  images) → moves; read by JS (`fetch`/XHR/`$.get`) → stays on origin; font → moves but
  needs CORS. Grep the JS for `$.get(`, `fetch(`, `XMLHttpRequest`, `.load(` on asset paths.
- Gate the switch on a live check: every moved CSS returns `text/css`, every font returns
  the CORS header for the real page origin, from an empty cache. Auto-revert on the first
  failure — a missing stylesheet blanks the whole page, unlike a missing image.
- A missing file served by the app often returns `200` + an HTML error page, not `404`.
  Verify the uploaded bytes/type, never just the status.

**Signal:** "move the static files / assets to a CDN / R2 / Cloudflare to cut bandwidth",
an app whose JS manipulates its own icons or SVGs.
**Next time:** classify by fetch type and set the CORS policy up front, before the first switch.
Related: [[single-server-deploy-survives-its-ssh-session]], [[steps-for-giga-checked-against-live-source]]
