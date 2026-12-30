---
name: bang-commands-are-copy-paste-ready
description: "Commands handed to Giga to paste (with `!`, or in an SSH terminal) must be copy-paste ready: no <placeholder> (zsh reads < > as redirection and dies with 'parse error near |'), no trailing question on the same line (zsh globbed 'right?'). A value Giga must supply (MFA code) goes as an obvious example plus 'change only the digits', or better a wrapper that validates the input. ALL-CAPS placeholders get run literally too; a user switch (`sudo -iu`) goes alone, since lines pasted after it are lost."
metadata:
  type: feedback
---

**In short:** when Giga needs to run something with `!`, give them the exact
line, ready to paste. If the command needs a value only Giga has, give a
validating wrapper (`aws-mfa 123456`), or a line with a realistic example and
"change only the digits". Never use a `<placeholder>` in a command meant to
be pasted.

**Why:** 2026-10-22, one credentials refresh:
- `<mfa>` was typed literally, then twice more as a real code still inside `<…>`. zsh read
  `<…>` as a redirection, and each try died with `parse error near |`.
- When the line was finally right, `123456` was the example value itself.
- Then a question was typed after the ECR login command on the same `!`
  line. zsh globbed `right?`, and the pipe broke.

Five rounds went to syntax rather than the task. None of it leaked, but only
because each failure happened before the command ran.

2026-10-28/29, a server setup pasted over SSH (same root cause, wider than `!`):
- `--token PASTE_TOKEN_HERE` was pasted and run as is (registration 404).
  Giga then sent the token and asked "put it in the string for me to copy".
  That worked first time.
- `sudo -iu <user>` plus `mkdir x && cd x` pasted as one block: the second line
  was swallowed by the user switch, and a 217 MB archive unpacked into the
  wrong folder. It worked in place, but only by luck.
- Lines copied from a web page's code box brought `$ `, `Copied!` and run-on
  `# comments`; Giga asked before pasting, and a clean block was given.

2026-11-03, Claude broke it itself: an SSH tunnel test went out with
`<your-ssh-user>@host`, and zsh answered `no such file or directory:
your-ssh-user`. The value was findable (the repo's key-deploy script names
the bastion user), so the line should have been filled in from the start.

**How to apply:**
0. Before writing a placeholder, look for the value (repo scripts, the
   client's config, an earlier screenshot). Usually it's findable.
1. In any `!` line Claude writes, no `<…>`, no `{…}` placeholders, no
   trailing prose. One command per code block.
2. A value Giga must supply → prefer a wrapper that checks the input format
   and prints its usage hint (`^[0-9]{6}$`). Otherwise give a filled-in
   example and say exactly which characters to replace.
3. After a parse error, give Giga the corrected full line with their value
   filled in. Re-explaining the placeholder rule doesn't help.
4. A short-lived value Giga can share (a one-time registration token): ask for it
   and hand back the filled-in line. Long-lived secrets never: use a clipboard
   loop (`xclip -sel clip < file; read -p "pasted? Enter"`) so nothing prints.
5. Anything that opens a new shell (`sudo -iu`, `ssh`, `su`) goes in its own
   block, with "wait for the prompt `user@host:~$`". Then verify the result
   yourself (read-only) before the next block.

6. **Anything that prompts for hidden input goes in Giga's own terminal, never `!`.** 2026-11-03:
   Claude suggested `! gh secret set NAME`. With no TTY, gh read an empty stdin and stored an
   EMPTY secret without a word; `gh secret list` looked fine, and only the deploy's own
   "secret is empty" guard caught it. Then Giga pasted the set command together with the next two
   commands at once; the hidden prompt could have swallowed the next line as the value (it
   didn't, by luck). Give one command per block, and say "paste only the value at the prompt".
   Verify by effect (the consumer accepts it), since secret stores never show the value.

7. **A secret on the clipboard dies when Giga copies the command.** 2026-12-21: a
   `T=$(pbpaste) …` install line failed twice with 401; the token check printed length
   106/166 and first chars `pbpa`, i.e. copying Claude's command had overwritten the token.
   Use a hidden prompt inside the command instead: `read -rs "T?token: " && echo && <check
   the token with a 200/401 curl> && <use $T>; unset T` (zsh syntax), run in Giga's own
   terminal. Print only length/prefix-free checks, never the value.
   2026-12-30, Claude broke this rule again: a `$(pbpaste)` line sent its own text as the
   token (a 400 JSON parse error). What worked with `!`: a script that is started first, polls
   the clipboard until a token-shaped value appears, accepts the browser's "Copy as cURL",
   passes it to curl on stdin and never prints it. Test it with a fake token and a local
   server before handing it over.

A leading space before `!` sends the line as a plain prompt and nothing runs (2026-11-06). If a `!` line arrives as text with no stdout, say it didn't run, then run it only because Giga asked.

**Signal:** Claude is about to write a command for Giga to paste (`!`, an SSH terminal, a server).
**Next time:** write it as Giga will paste it. If Giga will run it more than
twice, ship a validating wrapper instead.

Related: [[secrets-land-in-readme]], [[double-click-client-for-every-os]] (invisible characters)

2026-12-01, a lockfile repair handed over as a `!` line (same root cause: the line was never run in Giga's shell first):
- Try 1 died with `command not found: pnpm`: the tool comes from a version manager whose shims are on PATH only in an interactive login shell, not in the `!` shell.
- Try 2 ran, but the package manager refuses a lockfile with a missing entry unless given its explicit repair flag (the error text named it).
- **Next time:** before handing over a `!` line, run everything except the secret-needing part yourself (`<tool> --version` through the same PATH, the command with `--help` or a dry-run flag) and put the PATH prefix in the line.

2026-12-31, a cloud sign-in took four tries (same root cause):
- Three commands in one message, one with `NAME` in it: two were pasted as a single line.
- The sign-in then asked for a region, and `!` has no terminal to answer in.
- What worked: one line with every setting filled in, sign-in `&&` the check.
- **Next time:** find the profile and region first, then send ONE line. If a step may ask a question, pass the answer as a flag.
