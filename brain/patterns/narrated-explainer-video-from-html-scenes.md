---
name: narrated-explainer-video-from-html-scenes
description: "Narrated explainer videos built locally from HTML/SVG scenes: measured TTS durations drive the timeline, headless frames go to ffmpeg, so voice and motion can't drift. The scenes file is the source and the mp4 can always be rebuilt. For onboarding to a complex system: parts of 5–6 min, one idea per scene, recap + quiz."
metadata:
  type: feedback
---

**In short:** for an onboarding video, write scenes as HTML+SVG with narration lines.
Synthesise each line with a local TTS. Use the **measured** audio lengths to set every
animation cue. Screenshot each frame headless, encode with ffmpeg and add chapters
and captions. Nothing leaves the machine.

**Recipe (proved 2026-11-13: 6 videos, ~40 min, rendered about 5× faster than real time):**
- Install a local voice (`piper-tts` in a venv plus one `.onnx` voice) and ffmpeg.
  There are no cloud TTS calls, so work content stays local ([[nothing-leaks]]).
- Scenes: `<section data-title>` with an SVG and `<p data-say data-pause>` lines.
  Cues are relative to a line ("id+1.2", "id$"), never absolute seconds, so a
  re-voice moves the motion with it.
- Build: speak each line (cached by voice+speed+text), concatenate the audio and
  write the timeline, chapters and an `.srt`.
  Render: a deterministic `__seek(t)` page, screenshotted at 15 fps by parallel
  workers into libx264, then muxed with AAC and chapter metadata.
- QA: contact sheets of each scene's last frame, plus mid-scene stills. That caught
  overflowing labels, a travel dot ending on the wrong box, and SVG collapsing code
  indentation (fix: `white-space:pre`). A claims file maps each spoken fact to its source.
- Keep the `.scenes.html` (~20 KB) and a one-line `rebuild.sh`. The mp4 is
  disposable: it rebuilds in about 1 min per 5-min part.

**Pacing that worked for a learner new to the system:** a dense 9-min single cut was
"better, but the system is so complex". The slow cut was 5 parts × 4–10 min with
narration ~15% slower and longer pauses. Each scene teaches one idea, a route bar
shows where we are, and each part ends with a recap. The last part has a quiz with
a pause before each answer. If keeping every detail at that pace needs more parts
than agreed, add the part and say so; don't cram.

**Ticket explainers are short (2026-12-21).** For "explain this ticket and the plan" (not a
system onboarding), a 9-scene 4:57 cut was "very helpful but really long". The keeper was
5 scenes, 1:46, `speed` 0.85, gaps 0.7 s / 1.2 s, ~14 words a line, aimed at someone new:
what went wrong → our part → others' part → extras → order. Detail stays in the plan file;
the check script caps the duration at 120 s.

**Real artifacts on screen are copied, not recalled (2026-11-25).** A scene showing the
shape of a real record (a ticket's form fields) got one invented field from memory; a
re-fetch of the source caught it before render. Fetch the record, copy its fields,
and cite the fetch in the claims file. Under plain-language limits (≤14 words a line)
narration runs short: three 8-min floors needed 5 extra scenes. Fill with a worked
example, a record's anatomy or a hand-off scene, never longer pauses. Keep top-bar
chip labels to one word each: two-word labels overflowed the bar in 2 of 3 videos.
After any chip change, look at one frame per video.

**Check this recipe before the gate (miss, 2026-11-26).** Asked for "two video lessons", Claude's
gate offered an HTML stepper with a Play button as "(Recommended)" and labelled a real mp4 as
"needs ffmpeg + headless browser, slower", without reading this entry, though the engine had
shipped 5 videos the day before. Giga accepted the default, so the lessons came out as pages,
not videos. On "video", grep the brain for `video` first and offer this engine as the default;
offer the stepper page only as a quick extra.

**Same miss again (2026-12-24).** Asked for "video lessons" to share with a friend, Claude did
not grep the brain and told Giga that "video" meant an animated page with a play button. The
page worked, but the friend hit a sign-in wall ([[check-who-opens-it-before-choosing-the-format]]);
an mp4 could have gone out as a file or an unlisted upload. The page is right for the exercises
and test; the lesson itself should also exist as an mp4.

**Checking speech nobody here can judge by ear (2026-12-24).** For a narration in another
language: run every short clip through a local speech recogniser (37 of 38 matched; "tree" was
heard as "three", so that one went to Giga's ear), compare the audio level per segment with the
timeline (speech where a line is, silence in the repeat pauses), and give the text to an
independent language reviewer (15 real fixes). Longer corrected lines then broke the phone
subtitles, so rerun the layout check after every text fix. Voice quality still needs a person.

**Why:** a narrated, animated walk-through was the format the visual learner asked
for after lesson pages ([[visual-learner-diagram-first]]). Driving cues from measured
TTS durations removes the sync bugs that hand-timed video has.

Pacing evidence (2026-11-19): ~1,000 words of narration ran 7.5 min; trimming to ~830 words and shortening gaps (0.7 s line, 1.6 s scene) gave 6.0 min. Budget ~140 spoken words per finished minute and cut words before pauses.

**Signal:** "make a video", "explain it with motion and voice", or onboarding to a
system with many glued parts.

**Next time:** reuse the engine. Gate on the length and split, which hops to cover,
and the voice. Hand the mp4s over as plain-named files in a folder Giga browses
(see [[visual-learner-diagram-first]]).

Header gotcha (2026-11-25): the top bar holds the scene title, the chapter chips and the brand. With 8 chips, a title over ~15 characters wrapped the whole bar onto two lines, so it looked squashed. Keep titles short when there are more than 7 chips, and grab one still from every *new* scene after a render, not only the scenes that changed.

**Render gotcha, 2026-11-29:** headless-browser renders started from a *background* shell
failed on long videos (`page.screenshot: Timeout 30000ms`, ffmpeg "overread"), with 1 or 2
workers alike; a per-frame seek test showed no hang, and the same render in the *foreground*
took ~34 s. Cause unproven (OS throttling of background processes fits). Next time: render in
the foreground, one video per call.

**QA stills come from the caption file (2026-12-24).** Guessed timestamps for "the last frame
of each scene" landed mid-scene twice and once on the blank fade after the final line. Next
time: read each scene's last caption end time from the `.srt` and grab the still ~0.2 s before
it; for the final scene, never after its last caption ends.

**Story videos: approve the script before rendering (2026-12-24/25).** For a short story video
(not a lesson), Giga asked for text that was "more intriguing" with "more relevance". Claude asked
three style questions, never showed the new script, and rendered. All technical checks passed, and
the verdict was "I like the original more … details laying here and there, nothing structural".
- Show the full script as text first. It costs a minute to read, and a wrong script wastes the render.
- When a change to a liked version misses, ask what to **keep** from it, not only what to change.
- Structure for a comparison: one question, the story in order, the matches told as flowing story,
  one payoff. (Corrected 2026-12-25: a numbered "one, two, three" list broke the rhythm.) Jumping between the two stories lost the viewer. Drop characters who appear once and vanish.
- Passing checks (loudness, frames, captions) say nothing about whether the story works or the
  voice sounds human: a voice Claude can't hear was called "robotic". Send a 10-second voice
  sample with the script.
- Check the voice **model's** licence as well as the tool's: a local voice used for private lessons
  was non-commercial and could not go into a public video.

**Script-first worked, and what the voice needed (2026-12-25).** With the script approved line by
line before recording, the next versions needed only voice fixes, and the fifth was published.
- "Robotic" was partly the writing: short choppy sentences. Long flowing ones, plus a calmer
  setting of the same voice, fixed it. Ask for a narration Giga likes and copy its rhythm only.
- Don't pitch or slow a voice sample to make it sound older; Giga heard it at once as "weird".
- The same name came out differently between lines. Respell names for the voice, and compare the
  sounds of every occurrence with a phoneme recogniser; a word-level check passes both versions.
- To fix a few lines, re-record only those and prove the rest are identical files.

**The speech and language checks at scale (2026-12-27, 1 lesson → 30).** Reviewer agents, one
per block of lessons, found roughly 100 problems the layout checker had passed. Tell them to look for:
- test questions with two right answers;
- a foreign word that sounds like a word of the narration language: let the foreign voice say it.
Speech recognition on 841 clips flagged 65, almost all homophones or names. Rerunning the 17
suspicious ones on a stronger model cleared 12, so do that before re-recording anything. Say
plainly in the handover that no native speaker has read or heard it.

**A follow-up video must pass the list that made the first one liked (2026-12-29).** The second
story video opened on an unknown character, to avoid repeating the first one's formula. That broke
a rule already written down ("open with something famous"). Verdict: "it's hard to notice who is
the story referring to", old pictures "rewritten inside", too many side details. The remake was
approved in one round.
- Before recording, check the script line by line against the saved "what Giga likes" list. If a
  new goal (variety, a platform rule) conflicts with it, vary the middle or the look, not the opening.
- New video, new pictures: compare file hashes with earlier videos, and use each picture once.
- To make a likeness vivid, pair every step: same beat on both sides, one colour per side, name
  labels, split screens.

**A research video covers what the research found, or says what it left out (2026-12-31).** A
5:39 "how does my work connect to the rest" video explained the main chain. Giga's next question
was "which of these directly block mine, and which depend on it?". The full answer held seven
items the narration never named, plus its most useful line ("nothing blocks yours"). Giga then
opened the video hoping it covered all of it. Technical checks (length, sound, overlaps) had passed.
- Before rendering, compare the script with the list of items in the notes. Each one is spoken,
  or goes on a "left out" list in the handover.
- When the viewer owns some of the items, give them their own scene early: what blocks yours,
  what yours unblocks, what is only related.
