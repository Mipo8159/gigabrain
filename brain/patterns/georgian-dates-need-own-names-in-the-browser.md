---
name: georgian-dates-need-own-names-in-the-browser
description: "Chrome has no Georgian month or day names: toLocaleDateString('ka-GE') quietly returns English. Carry your own names and number rules for a small language, and test that no foreign words are on the page."
metadata:
  type: reference
---

**Rule:** for a page in Georgian (or another small language), do not rely on `Intl` or
`toLocaleDateString` for month names, day names or number style. Keep them in the page's
own word list. The browser does not report a missing language; it falls back.

**Why:** 2026-12-29, a two-language statistics page. Node printed correct Georgian dates,
so the code looked right. Chrome showed "Nov 29 – Dec 28, 2026" on the Georgian page.
Only a test that walked every visible text and looked for Latin words found it.

**How to apply:** (1) one word list per language, including months, weekdays, thousands
gap and decimal mark; (2) tests: same keys in both lists, same `{0}` blanks, no word equal
in both, no Latin words on the Georgian page and no Georgian on the English one;
(3) load the font yourself and check that the ₾ sign is in it: in Noto Sans Georgian on
Fontsource it sits only in the `latin-ext` file.

**Signal:** "make it in Georgian too", `ka-GE`, a date or price on a translated page.
**Next time:** write the "no foreign words" test before translating.
