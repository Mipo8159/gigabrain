---
name: sql-handed-to-a-human-to-run
description: "When Giga runs Claude's SQL in a DB GUI: unique aliases + GROUP BY position, one-row totals over long grids, and read the GUI's output pane before the grid (on error the grid is a stale earlier run). 2026-12-07."
metadata:
  type: feedback
---

**Rule:** SQL that Giga runs and screenshots back must survive the GUI round-trip:
1. Alias with names no joined table can own (`acct_type`, not `user_type`) and
   `GROUP BY 1`. Legacy tables carry surprise columns, and MySQL then calls the
   alias ambiguous.
2. Prefer a one-row total (`COUNT`, `MIN/MAX` dates) over a per-week grid. A
   screenshot cuts a long grid off and the tail is lost.
3. Before reading any numbers, check the output/log pane. When a query errors,
   the GUI keeps showing the *previous* result grid under the error.
4. Say "cursor inside the query, Ctrl+Enter" so one statement runs, not the script.

**Why:** 2026-12-07: an aggregate query errored ("column … in group statement is
ambiguous") while the grid below still showed numbers. They were plausible but
impossible (one group value repeated on 6 rows), and they were almost quoted. The
next per-week grid screenshot stopped at week 30 and needed a second total query.

**How to apply:** before handing over SQL, rename any alias that could match a
column name in a joined table. Add a one-line totals query. Ask for the output
pane together with the grid.

**Signal:** "give me the queries to run", a DB GUI screenshot coming back.
**Next time:** ship the totals query first; reject any grid whose shape the
GROUP BY can't produce.
