---
name: convert-phone-video-in-the-browser
description: "Accepting phone clips in a web upload: convert to H.264 MP4 in the browser (WebCodecs via mediabunny) and handle HDR, lost audio, high frame rates, GPS metadata and devices that cannot decode HEVC."
metadata:
  type: project
---

**In short:** phones record HEVC, HDR and large files that many browsers will not play.
Converting before upload needs no server work, but it fails quietly in four ways.

**How to apply:**
1. **HDR:** if the size does not change, frames may not be redrawn and keep HDR colours. Force a redraw.
2. **Sound:** a track that cannot be converted is dropped without an error. Check the
   discarded tracks and tell the user.
3. **Frame rate:** cap slow-motion clips (120 → 30), or the file stays large.
4. **HEVC:** decoding depends on the device; desktop Linux Chrome cannot. Refuse with a clear message.
5. Strip GPS metadata, write the index at the front (fast start), and store a still image per video.

**Why:** 2026-12-25, a reviewer agent found 1–3 after the happy path had passed; synthetic
clips then proved the fixes. An 11 MB clip became 1.6 MB. Not proven on a real phone.

**Signal:** "upload videos the same way as images", users on phones.
**Next time:** make one test clip per failure (HDR, 120 fps, PCM sound, HEVC, corrupt) before building.
