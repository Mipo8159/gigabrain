---
name: move-a-live-shop-count-every-flow-before-and-after
description: "After moving a live site to a new server, pages can all be green while a third party silently refuses the new address and the last days of data stay behind. Compare per-flow daily counts old vs new, test each outside service by its outcome, and restore missing rows knowing that staff can act on them at once."
metadata:
  type: feedback
---

**Rule:** a server move is done when each business flow (new account, guest order,
account order, message sent, payment) has a count on the new server that fits the old one.
Pages answering 200 don't show this.

**Why:** 2026-12-28, a web shop two days after its move:
- The message company refused every code. Its answer means "wrong login or blocked address",
  and the shop ignored the answer and always said "sent". Accounts went from about 20 a day to
  0, and guest orders to 0, for two days. One count per flow would have shown it the first morning.
- The new database came from a copy three days older than the switch, so 30 orders and 80
  accounts stayed on the old server until a customer complained.
- The missing rows were restored correctly, but the unfinished-orders list is a **button** for
  staff. One customer had two paid attempts there. Eleven minutes after the import staff clicked both,
  and two orders and two deliveries were created. Claude knew this risk and had put the warning
  only in its reply to Giga.

**How to apply:**
1. Before the move, list every outside service (messages, email, bank, delivery, stock) and ask each
   owner: "do you allow only certain addresses?" Send them the new outbound address early.
2. From the new server, prove one real outcome per service (the message reaches a phone), and read the raw
   answer. A "sent" text in the page proves nothing.
3. Note the time of the last copied row and of the switch. A difference is missing data: copy it the same day.
4. The next morning, put daily counts per flow side by side, old and new. A flow at 0 is an outage.
5. Restoring rows: check the storage engine first (some have no transactions, so use a lock, a log of every
   added row, and an undo that keeps rows used since). Then ask "what can a person or a job do with this row the
   minute it appears?" Hold back duplicates until someone decides, and get the warning to the people
   who click **before** the import.

**Signal:** "we moved to a new server", "a customer paid but there is no order", "the code doesn't arrive".
**Next time:** run the per-flow count first; it finds what page checks can't.
Related: [[probe-a-locked-api-by-its-error-order]], [[side-effect-jobs-must-not-fail-after-send]], [[prove-integration-without-real-target]]
