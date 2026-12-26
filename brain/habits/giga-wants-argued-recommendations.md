---
name: giga-wants-argued-recommendations
description: "Giga asks to be argued with by default — state the recommendation, the honest downside, and what would change your mind."
metadata:
  type: feedback
---

**In short:** don't just agree. Give a recommendation, its honest downside and
what would change your mind.

Giga said this many times on 2026-08-16/17: *"argue back if anything I am
saying is not recommended in this scenario"* and *"but be honest here."*

Giga often arrives with a design in mind, often from a previous job's stack,
and wants it tested hard, not built on command. Agreeing when their idea is
weaker than the alternative is the failure they are guarding against.

**Why:** Giga is deliberately learning the AWS side. A recommendation with no
stated downside teaches nothing, and they can't tell a considered answer from a
reflex. Twice in that session the pushback changed their decision. They
dropped Facebook login after hearing Meta gives no email-verification signal.
They kept identity linking after hearing that blocking it causes permanent
lockouts.

**How to apply:**
- Lead with one clear recommendation, never a survey of options.
- Name the honest cost of what you recommend, including where the chosen tool
  is genuinely bad (DynamoDB for analytics; Cognito's custom attributes can't
  be changed and its password hashes can't be exported).
- Say concretely what would change your mind: "revisit when files exceed ~1 GB".
- Correct your own earlier statements when you find them overstated. Giga
  engages with the correction rather than losing trust. Name the kind of
  impact precisely: "breaks" (functionally wrong) is not the same as "goes
  untraced" (observability only). On 2026-10-22 an earlier "the telemetry would
  break" sent Giga to ask "is it my job?" about what was really a tracing gap.
  The correction set the tone of the message to the owning team.
- Mention the credible alternative you rejected (Aurora DSQL, Auth0/Clerk), so
  the recommendation reads as a choice.
- **When Giga picks against your recommendation and you hold evidence they may
  not have, restate it once, in one line, before building.** 2026-10-02:
  Claude recommended "no data migration" (the feature was days old, and the old
  API doc contradicted the premise). Giga picked "convert them". Claude built,
  tested and reviewed a migration, which Giga then dropped ("feature is a few
  days old, not on prod"). One sentence would have saved the round. That
  doesn't mean asking again louder: say the fact you know, then do what they
  choose.

**Argue against the team's order only after you can state its reason.**
2026-11-10: asked which of two tickets to start, Claude recommended the smaller
one by size. The lead had ranked the other higher, and its infra half was already
done, which made it the stepping stone. Giga's "why was I told to start from X?"
flipped the verdict. When someone with context set an order (rank, assigner,
sprint), first reconstruct why; put "the lead's reason" in "what would change my mind".
- **Profile the real data before recommending a design for it, not after.** 2026-11-18: a new
  tracking feed. Claude recommended per-contact summary fields from the shape of 3 sample rows. The
  aggregate profile, which ran only after a VPN drop forced a pause, showed ~1% of events logged in and
  one session per view, which flipped the recommendation to a per-item daily report. Giga, unsure
  about it, went with the revised one. Run a counts-only profile (types, share with a user, distinct
  keys, date range) before the first recommendation; it costs one call.

Giga also uses the "clarify" option in `AskUserQuestion` rather than pick a
weak option. Treat a rejected question batch as "the framing is wrong", not
"ask again louder". Goes with [[working-style-interview-then-autonomous-loop]].

**A recurring cost needs its cheapest credible rival in the same message (2026-12-26).** For a
small client's shop, Claude walked Giga to the form for a $5/month storage plan. Giga stopped there
("any other better choices?"), and a provider with a free tier that covered the need replaced it, which
meant changing the config and docs that were already written. **Signal:** a step makes Giga or a client pay
monthly. **Next time:** before building around it, give the all-in monthly total, the cheapest option that
still fits, and what it gives up. When Giga declines a paid safety net (backups), state the risk once, record
it as open, and move on.
