# Prompt log: before → after → why

Real prompts, rewritten. `/curate` appends `prompt-lesson` candidates here.
The goal is to *see* your own patterns change over the months.

---

### 2026-10-01: Debugging (seeded from history)
- **Before:** "help me fix this" + 51 pasted lines
- **After:** "Expected the course list to load; it 500s since yesterday's
  migration. Error below. I suspect the new `creatorId` FK. Reproduce it
  first, then fix."
- **Why:** expected/actual + what changed + a hypothesis cuts the search space
  from "anything" to "check one thing first".

### 2026-10-01: Feature request with no proof
- **Before:** "add another endpoint … compare the header with the active version"
  → later "is everything set?"
- **After:** same spec + "Done when: a curl with an older x-app-version returns
  `updateRequired: true`, with a newer or equal one `false`, and the migration
  has run locally. Show me both curls."
- **Why:** "is everything set?" asks Claude to grade its own homework. A
  done-criterion makes it prove the work.

### 2026-10-01: Learning lab
- **Before:** "step 1"
- **After:** "Step 1, outbox, tutor mode. I write the relay. Give me the
  failing test and the table; hints only when I ask."
- **Why:** the first version gets you code to read; the second gets you a
  skill you can use.

### 2026-10-02: Feature with late constraints
- **Before:** "the coinAmount coming from client side is in euros … rate 1 = 10 …
  if nothing is provided it sits as null … help me roll out the agents" → two
  turns later: "we don't need this conversion on migration level, the feature is
  a few days old, and not on prod"
- **After:** "In core, external-content create/update: client sends coinAmount
  in EUR; store coins = round(eur × 10); responses in EUR; null → free lesson on
  approve. No data migration: not on prod. Done when: €4.99 stores 50, null stays
  null, tsc clean. Use build-loop; reviewer before handover."
- **Why:** constraints you already know ("not on prod") remove whole branches of
  work; stating them first cost one question instead of a built-and-deleted
  migration.

### 2026-10-01: State the end goal in the first message (from inbox)
- **Before:** "explain what AI setup we have" → "plan" → "fresh start, rate me,
  maximise Claude"
- **After:** "Goal: maximise how I use Claude and track my growth. First rate my
  current usage from history, then propose a repo to hold it. Keep answers short."
- **Why:** two answers went to goals the third message superseded.


### 2026-10-02: Bug report missing the facts that decide it
- **Before:** "QA can't update the external content, began when I started wrapping the
  returned URL with the CDN … for a 30 minute video admin panel does not show anything,
  AWS says key not found. diagnose, analyze, plan and resolve"
- **After:** "QA, submissions 44/46: PUT returns 500 since the CDN wrapping (expected 200).
  A 30-min upload opened in admin right after submit shows NoSuchKey; a 20-s one plays.
  I suspect the signed URL. Access ready: SSO fresh, VPN on. Done when both work on QA.
  Split it: logs in background, admin fix in a worktree."
- **Why:** "what changed" was the best part and found bug 1 fast. IDs, the exact error and
  "right after submit" would have removed about 10 tool calls of searching, and stating
  access up front avoids dead ends mid-investigation.

### 2026-10-02: "Done when" that can't be checked, and a scope that hid the real gap
- **Before:** "check admin repository, add the changes to admin side that allows SUPER_ADMIN role
  user to change the user grade … done when: admin can successfully change user grades without
  any issues. use agentic workflow"
- **After:** "Let only the top admin role change a user's grade (all enum values). Check where it's
  enforced, admin and core. Done when, on local core (I'll run it on :3010, login in
  `.env.local`): the top admin sets all 4 grades via the UI, the DB matches, and a lower admin gets
  403. Background reviewer before handover."
- **Why:** "admin side" was the wrong layer: the server let the lower role write the field, so a
  UI-only fix would have passed the stated criterion and still been open. "Without any issues"
  named no environment, user or check, and missing access (core not running, no login) pushed the
  live proof into a second round.

### 2026-10-02: "analyze following" vs. a question with a decidable done-criterion
- **Before:** "analyze following" + a pasted ticket (then a steer: "not too long").
- **After (Giga's own second prompt, good):** "check if backend plays any decisive role …
  definition of done is the definitive answer whether this could be achieved from the backend side"
- **Why:** the first prompt left the deliverable open, so the answer covered infra, mobile and
  backend broadly. The second named one yes/no question and what counts as done. That got a
  firm answer with its reasoning in one round.

## 2026-10-02: build prompt with a decidable, counted done (good)
- **Prompt:** "define done, when user gets push notification sent when admin approves or rejects … if 2 rejects and 1 approval, 3 push notifications should be sent to the creator."
- **Why it worked:** a concrete example with a count turned "notify on review" into a test
  (3 jobs for 3 reviews, 409 → no 4th). It drove the jobId-per-entity design and the local proof.
- **Still missing:** env and access ("local Docker; no real device token; QA env after push").
  That came 3 prompts later and cost an extra verification round.

## 2026-10-03: a long autonomous delegation (good scope, missing boundaries)
- **Before:** "spend some more time, somewhere around 20-30 minutes, to reanalyze everything the ECC
  repository does and absorb every precious detail into gigabrain … until we are left with a kit
  that is easy to use and adjust to all the existing projects."
- **After:** "Absorb ECC's architecture into gigabrain as a kit for my projects. Done when: `kit
  apply` works on a scratch clone and `kit doctor --all` is clean. Budget ~30 min. Allowed: edit
  and test inside gigabrain + temp dirs. Not allowed without asking: other repos, ~/.claude,
  commits, pushes."
- **Why:** the goal and the time budget were clear, and the run was autonomous as wanted. But with
  no done-line or action boundary, Claude chose both. It stopped twice to hand back outward actions
  (install, other repos), and the session ran far past the budget while review passes kept finding
  issues. A boundary line turns "may I?" stops into decisions made up front.

## 2026-10-04: a "make it region bound" request (good done-line, missing scope + access)
- **Before:** "when external content is created it should be created within the region scope … analyze,
  plan and execute the changes, definition of done is the regionally separated external content for
  admin to review and the reel or lesson created from them on approval." (Two prompts later: "that should
  also include the course creation … my-channel should create them in user region".)
- **After:** "Make external content region-bound across every entry point: submit, my-channel create,
  admin list/get/approve/reject, reel/lesson on approve. Done when: a local run shows each admin region
  sees only its rows, and a mismatching X-Region-ID still stores the user's region. Access: SSO valid,
  local admin login <x>. Report what already holds before changing anything."
- **Why:** the done-line was decidable, which is progress. But the entry points arrived one at a time, so
  the proof ran twice, and the expired SSO and missing admin login cost a round-trip. Most of the
  feature already existed, so "report what already holds" turns a build into a gap check.

## 2026-10-05: "build me an exporter" (good goal, no done-line, no access plan)
- **Before:** "help me create a framework-like code, that regenerates new csv bundles needed for CRM imports… on run fetches all the data + fresh ones… each consecutive run should fetch all the new rows… run on command and on cronjobs."
- **After:** "Build an incremental exporter: both ERP DBs → one CSV bundle per run (stores, sellers, products, contacts, card-receipt deals, items, store-day totals). Done when: offline tests pass, a live backfill's counts match the DB, an immediate rerun emits 0 rows, and store-day revenue equals payments per store for one day. Personal data behind a flag; history from 2025-01-01. Access: VPN up (drops ~50 min). Allowed: read-only queries, local files; ask first: anything on the server."
- **Why:** Claude had to ask 4 option questions and write the proof list itself. The VPN drop cost two waits. Stating done, scope and access up front turns that into zero questions.

## 2026-10-05: "find more repos like ECC" (rich goal, no done-line or output shape)
- **Before:** "could you search for more of such repositories … adept in AWS, message brokers, horizontal scaling, system design, DDD, databases, nodejs, kubernetes … list the best ones, which we can clone and learn from … with visualization and sample project generation." Next prompt: "please make a list of these repos and put them in one readme file, alongside the plan."
- **After:** "Find repos like ECC for <topics>. Done when: a README in library/candidates/ lists ≤5 to absorb, plus repos to clone and to read, each with stars, last push, licence and the exact subset to take, plus the gaps no repo fills and a phased plan with a proof per phase."
- **Why:** the topic list was excellent. The missing output shape cost a second prompt, and the missing licence criterion left Claude to discover that the most attractive skills had no licence.

## 2026-10-05: "plan ahead … move me to perfection" (good ambition, uncheckable goal)
- **Before:** "plan ahead, to guide me with hints and appropriate suggestion on how better utilize claude along the way, in order to cover up and fill all the gaps which now exists. constantly evaluate and keep track of my interraction and try to move me to the perfection"
- **After:** "Turn the gaps from your assessment into a roadmap at ~3 h/week. Done when: me/roadmap.md lists each gap with a due date and a proof, the coach hook shows the current step every session, and /retro moves it. Use the existing scorecard for tracking, no new tracker. Targets: scorecard dims, not 'perfection'."
- **Why:** "perfection" and "constantly evaluate" can't be checked, so Claude had to invent the targets and ask 4 questions (pace, plugin go/no-go, coaching strength, domains). Naming pace and tracking place up front leaves only the real decisions to ask.

## 2026-10-05: "new channel should be isPublished:true out of the box" (clear, missing reach)
- **Before:** "help me fix on more thing. when user creates his own channel via my-channel endpoint, it should be isPublished:true out of the box"
- **After:** "New creator channels start isPublished:true. Existing unpublished channels: backfill yes/no (local only; QA ask first). Empty channels in public lists: OK / hide until first lesson. Done when tsc + eslint are clean."
- **Why:** the change was one line and needed no questions. But a default flip always raises two more decisions: rows that already exist, and what becomes visible. Claude had to hand both back as open questions at the end.

## 2026-10-06: "generate a new nestjs project … step by step" (rich goal, three tasks, no done-line)
- **Before:** "please generate a new nestjs project, all is missue, this project should be split and evolved piece by piece … users, issues, audit-logs, search, analytcs, devices … Nestjs, kafka, sagas, postgres, elasticsearch … grpc for auth checks, clickhouse … another goal is to improve our gigabrain, which should definately be onboarded … teach me how to write better promps along the way"
- **After:** "New Nest lab `newEra/tracker`, Jira domain, stack: <list>. Monolith first, one pattern per step, animated artifact per step. I write each step's core; you scaffold, test, visualise. Step 0 done when: compose + e2e green, an invalid transition returns 409, the artifact is published, kit doctor clean. ~3 h/week. issue-flow: delete after porting. Ask first: anything outside the repo."
- **Why:** the stack and domain were complete, so one question batch was enough. Missing were the done-line, who codes, the pace, and the repo name. "all is missue" was unreadable, and issue-flow was deleted before anything could be ported from it.


## 2026-10-12: "build the audit mode … read requirements, and potential submission or claim file … give out suggestions"
- **Before:** "allright, buld the audit mode, I need to have the abiliy to analyze and plan accross codebase. read requirements, and potential submission or claim file … then plan ahead and analyze what is going on and give out suggestions around it."
- **After:** "Build audit mode for intent-reviewer: whole repo + requirements file + optional claims file → status per rule with file:line, overclaims, ranked fix plan, no fixes. Done when bin/eval-intent passes the old 7 cases plus one new audit case. Budget: ≤10 agent runs (I'm on Pro)."
- **Why:** the scope was clear and Claude had already proposed the proof one turn earlier, but the prompt didn't adopt it, so the done-line and the run budget (which mattered after the usage question) were Claude's guess.

## 2026-10-12: "help me improve the gigabrain … use claude AI to its best capacity" (goal without target)
- **Before:** "help me improve the gigabrain by adding more features to it, or by expanding its knoweledge. the goal is to use claude AI to its best capacity"
- **After:** "Do the roadmap `Now:` step (phase 1: plugin scoping). Done when `claude plugin eval` is green for the core skills and a Nest repo lists no homelab skills. Budget 2 h, install allowed, ask before touching other repos. Retire: network/homelab/seo; opt-in: media, content."
- **Why:** "more features or more knowledge" points the wrong way. 52 library entries were still unproven, and the gaps scored 0 were habits, not knowledge. The roadmap already named the next step, and the coach hook injects it into every prompt. Claude spent one turn steering back to it plus a 4-question batch.

## 2026-10-13: "keep the work going all night … make gigabrain adept in visualizations" (overnight delegation)
- **Before:** "yes, keep the work going all night, I am going to sleep. if token limit will be reached, just pause till they resume. … also make gigabrain adept in visualizations, explanations and creating teaching platforms with neat diagrams"
- **After:** "Overnight, unattended. Tracks: (1) process/CORE evals with ablation, (2) teach skill + one lesson per domain. Done when: each track's results are in NOTES.md plus a cut-list in inbox/, and every lesson passes a headless render check. Never commit, push or publish. On a usage limit, pause. Report: inbox/morning-report.md with the decisions I need to make."
- **Why:** it was a good delegation: clear authority, a rule for limits, and Giga stayed out of the loop. But "adept in visualizations" had no proof, so Claude defined the checker itself. Naming the report file and the "decisions for me" section up front also makes the morning handover predictable.

## 2026-10-14: "enrich the learnings with more modern diagrams … all of my lessons … 2026 standards" (build + research in one line)
- **Before:** "could you enrich the learnings with more modern diagrams and also start better explanations and add more interractions. is tehre any known skill or repository out there that is already doing this? I want all of my lessons to be as comprehensible from start to finish and up to 2026 standarts as possible"
- **After:** "First: is there an existing skill/repo for interactive single-file lessons (adopt or borrow?). Then upgrade teach + rebuild all 9 lessons. Done when bin/check-lesson (made stricter: predict-reveal, live figure, steppers with Back, recall, phone) passes on all 9 and I approve kafka. Offline pages, 3 agents at a time."
- **Why:** goal and scope were clear and the research question was well placed up front. "2026 standards" and "comprehensible" had no proof, so Claude had to propose the checker rules and the rollout in a 4-question batch (Giga answered in one go, choosing "all 9 at once").


## 2026-10-14: "something like an exe file … once clicked creates folder with all csv files" (outcome without channel)
- **Before:** "the client should be able to download those data csv files … I need a simple solution, something like an exe file. that when clicked initiates the download process and updates files. folder -> .exe file, once clicked creates folder with all csv files."
- **After:** "Client downloader for a non-technical user. Windows for sure, Mac/Linux nice-to-have. Delivered as a private GitHub repo; I configure server + token in a .env on their PC, they only double-click. Each click pulls fresh data first, then downloads only new files. Done when it works against localhost on my PC, twice in a row (second click: nothing new)."
- **Why:** the outcome was clear and Claude built it in one pass. But the channel (zip vs repo), the OS list and "who sets it up" came 3–4 prompts later, and each one rebuilt the packaging. The final shape was in the last prompt; putting it in the first would have saved two rebuilds.

### 2026-10-15 · exams for every lesson + an AWS SAA track
- **Before:** "I need to be able to learn quick … please impart exams also in our studies. make 5 exam tickets for each parts … aws_associate … 5 variants for that exam, as close to it as possible … questions with 4 or more answers."
- **After:** "Add exams: 5 variants per topic (20 scenario questions, 4+ options, architecture at scale, snippets OK), plus `aws-associate` = 5 × 65 SAA-C03-style variants, exams only. Done when every file passes a checker, a docs fact-check of ~10% AWS keys finds 0 wrong, and my first attempt lands in a log you can read. Long coding tickets are out; I code in real projects."
- **Why:** sizes, audience and the AWS target were clear. Missing: the proof, and the "no long coding, snippets yes" boundary, which surfaced only in the answer to the lessons question.

### 2026-10-15 · "I'll be away 3-4 hours, what can you work on?"
- **Before:** "I am going to be away for 3-4 hours. is there anything productive you can work on for gigabrain? … advice me what can this 3-4-5 hours could be spend on? so you work while I will be absent"
- **After:** "Away ~4 h, Mac kept awake. Do the exam fact-check (AWS first) then CORE regression evals. Done when each question has a sourced verdict, check-exam is 0 and a verifier confirms a sample. Fix in place, workflow ≤10 agents OK, stop cleanly at usage limit, no commits."
- **Why:** handing the choice to Claude worked, since it picked from the handoff's open items. But the done-line, the limit rule and the agent budget all came from a 4-question round. Keeping the Mac awake would have saved 2 of 9 agents.

## 2026-10-15: "I asked yu to create a portable and multiplatform tool … check if eveything is in place" (requirement-anchored audit)
- **Before:** "I asked yu to create a portable and multiplatform tool for me to give to my client. an executable file … only configuration needed is the server address and API_KEY … formatted for bitrix system in a way that requires couple of clicks to upload. check if eveything is in place"
- **After:** same requirement, plus: "Done when you give me a pass/fail per requirement, checked on the real files (latest bundle, binaries, server binding), and a fix order. Read-only: change nothing."
- **Why:** restating the requirement was the strong part. It turned "is it ready?" into a checklist, and the audit found the gaps outside the tool (localhost-only server, import format). A done-line with the output shape and "read-only" would have fixed the report format and the boundary up front, instead of leaving both to Claude.

### 2026-10-17 · idle-time scan, then "do everything you listed"
- **Before:** "time for an idle work … take a deep search for public market … analyze current weight of my repository … at what percentage would you evaluate we are utilizing claude codes powers", then "1. worktrees and agent teams … 2. observability … 3. anything cool … 4. everything you have listed".
- **After:** "Idle, ~3 h, $10 cap. (1) Scan public Claude Code setups: ranked top 5 with a primary source and a cost for each. (2) Repo weight: one table, what to prune. (3) A utilization % against the docs' feature list. Then build items 1–4. Done when each has a proof (test, eval or run), the reviewer has passed the diff, and nothing is committed. Ask before deleting files or spending over $5."
- **Why:** the four numbered asks were clear, and the list worked as scope. There was no proof, budget or output shape, so a 4-question round set them. The A/B test then ran over the $5 estimate because no cap was stated.

### 2026-10-18 · unrelated side project started in the brain repo
- **Before:** "could you also create a learning page for <hobby>? … some playground where I input … do not mess this up with gigabrain a lot, I just need to have a detour cours in /learn catalog", later "could we improve … with additional capabilities, such as … and more", and at the end "create another repository … take everything … and remove them from gigabrain".
- **After:** "New side project, not gigabrain: make ~/projects/<name> and start a session there. Build a lesson page on <hobby> with a planner: inputs <sizes>, outputs <list, layout, warnings>. v1 scope: <items>. Done when an independent script checks the planner's numbers for <one test case> and the page opens offline."
- **Why:** "don't mess with gigabrain" was the real constraint, but it reached the repo split only at the end, after two builds and a migration. Naming the home, the v1 scope and the proof in the first prompt removes the move and both question rounds. "…and more" left the scope open, so every option got picked and round 2 doubled in size.

### 2026-10-18 · spare tokens, no stop rule
- **Before:** "I have 100$ subscription, and I have too many tokens to spare … sharpen whatever repository we have … I can spare huge amount of tokens for overnight work"
- **After:** "Overnight, ≤40% of the weekly limit, no commits. First measure the ceiling (always-on tokens, last cuts). If a scout pass shows under 10% savings, stop and propose where the rest of the budget pays more. Done when inbox/night-<date>/REPORT.md has a before/after table and every check pass/fail."
- **Why:** "too many tokens" invited spending, not a result. The night found a 5% gain; a stop rule would have redirected the budget after the scout instead of running all six tracks.

### 2026-10-19 · compaction goal with no finish line
- **Before:** "start working on compacting our gigabrain, so it stays thin but sharp as still nevertheless, so it consumes less tokens and less time."
- **After:** "Compact gigabrain. Done when always-on context is under 3.5k tokens (`bin/budget.py`), trigger evals stay 9/9 and the process evals don't drop; CORE wording is off-limits. Hand me one script for anything you can't apply."
- **Why:** "thin but sharp" is a direction, not a target. A number and a no-regression bar let Claude stop at the right point, and the "one script" ask is what closed the round in a single command.
### 2026-10-20: Infra goal stated late
- **Before:** a pasted credentials note + "how to enter the server?", then the goal four prompts later.
- **After:** "The client rebuilt their on-prem box for our sync service. Goal: anyone I give an API key downloads fresh data with the downloader exe, no VPN. Done when the exe on a non-VPN laptop pulls a bundle from https://<host>. Access: VPN up, login is in my secrets file (don't read it). First get me in, then tell me what blocks the goal."
- **Why:** the goal decided everything that followed (no public SSH, self-hosted runner, one port). Stated first, it skips three explain-only rounds, and a secret named by location never lands in the transcript.

### 2026-10-20 · "what is the most used repositories in last month?"
- **Before:** "allright, now what is the most used repositories in last month?"
- **After:** "Rank repos by PRs opened since 2026-09-20, for my team (3 named teammates) and org-wide, top 10 each. Done when I see one table per scope and the gaps (rate limits, search caps)."
- **Why:** "used" could mean PRs, commits, deploys or traffic. Naming the metric, window and scope removes Claude's guess and makes the numbers comparable later.

### 2026-10-20 · "run onboard everywhere we will be potentially working first."
- **Before:** "run onboard everywhere we will be potentially working first."
- **After:** "Run /onboard-project on the repos for my 3 tickets plus the team's 7 busiest. Client kind, one shared local memory, don't touch team CLAUDE.md files. Done when kit doctor is clean and git status is empty in each."
- **Why:** "everywhere" meant 3, 12 or 48 repos; the three constraints were exactly the 4-question batch Claude had to ask. Naming them saves that round.

### 2026-10-21 · "up to the compose, I need it up and running"
- **Before:** "allright, up to the compose, I need it up and running, as best as In my abilities to utilize it as best as I possibly can"
- **After:** "Bring the local compose stack up: my team's services + their deps + Kafka UI/Grafana. Done when up.sh status is green, every gateway route is non-502 and I can log in at :8080. Allowed: builds, single-container restarts, local DB fixes with a backup. Ask first: wipes, stopping the stack, AWS. Never commit."
- **Why:** the done-line and the allowed/ask-first list were exactly what Claude had to ask, and later had to re-ask when "nothing remade" turned out to mean "no commits".

### 2026-10-22 · "could you make sure it works end to end yourself?"
- **Before:** "could you make sure it works end to end yourself?"
- **After:** "Prove the local stack end to end: a smoke script (containers, gateway routes, UIs, kafka/dynamo/sqs/s3/redis) that exits 0, plus one real request traced to where it lands. Allowed: local test data, restarting a single service after asking. Never: restart the stack, print secrets, commit."
- **Why:** Claude had to pick the proof and later stop to ask about restarting one service. Both were knowable up front, and the stop cost a round.

### 2026-10-22 · "help me break down and analyze task <ticket url>"
- **Before:** "help me break down and analyze task <ticket url>"
- **After:** "Analyze <ticket>. Done when: a table of every caller of the endpoint (file:line) across all repos, where each query's text comes from, and whether it can hit the deprecated feature; plus a draft ticket comment I approve before posting. Read-only; ask before posting."
- **Why:** the first answer covered only the main poller. Giga's later "are you absolutely sure?" (a good prompt) forced the recheck that found a second caller passing customer JQL and one unverified claim in the draft comment.

### 2026-10-22 · "pleas explain this task … help me understand where the necessary changes need to be applied"
- **Before:** "<ticket url> … explain this task in best and simplest way possible and help me understand where the necessary changes need to be applied"
- **After:** "Explain <ticket> simply, then verify it. Done when: a verdict per layer (code in all repos, public request path, live AWS read-only, prod traffic in New Relic) with the gaps named. Access: AWS CLI read-only approved, New Relic via my browser. Post nothing until I approve."
- **Why:** the verdict was rebuilt four times ("are you 100% sure?"), each time adding a layer (proxy WAF, live AWS, NACLs). Naming the layers and the access up front would have made it one pass.

### 2026-10-22 · "I am writing a personal message to devops. could you make it simple and understandable?"
- **Before:** "I am writing a personal message to devops. could you make it simple and understandable?"
- **After:** "Rewrite the DevOps message as a Slack DM to the package owner: 5 lines max, no code, one clear question (you or me?)."
- **Why:** the first draft was written for a channel, with code and a volume caveat. Naming the medium, length and the one question up front gets the DM in one pass. Giga's sent version (adding the version range and an honest "Claude's finding" note) worked: the owner answered in 2 minutes.

### 2026-10-22 · <pasted DM> + "this is my interraction with devops about telementary, closely related to my slack update task"
- **Before:** a pasted DM thread plus one line of context, with no ask.
- **After:** "Context: the DevOps DM below. Goal: a PR to the telemetry lib that fixes fetch tracing for the Slack upgrade, plus only the security updates that are safe. Done when: a test fails before and passes after, and I know exactly which security fixes reach services. First: plan + a ticket draft I can file; ask me once."
- **Why:** the session spent ~8 prompts discovering the deliverables (ticket, scope, security meaning, local E2E). Naming them up front, plus "every claim measured" (which Giga had to ask for later), would have produced the scoped plan in the first reply.

### 2026-10-23 · "full end to end test of our telemetry and slack update … see the test run finished … and the telemetry showing it in trace … on local"
- **Before:** named the observable result and the environment. No entry point, no stop rule, no allowed/ask-first.
- **After:** "Local E2E for <ticket>. Done when: one run-finished posts to my sandbox Slack and Grafana shows a `chat.postMessage` span after the swap, none before. Enter at the Kafka topic if the UI blocks twice. Allowed: local DB/containers; ask first: anything outside compose."
- **Why:** the observable carried the session. The missing entry point cost ~8 rounds of login, password and permission fixes in the UI before switching to the topic, which worked first time.

### 2026-10-23 · "could you help me create a PR for <ticket url>? check overall <work> jira patterns and also pattern for our slack ticket, create it in similar fashion"
- **Before:** named the reference ("our slack ticket", which turned out to be the linked ticket's PR), but not the length, the attribution wish or the done-line.
- **After:** "Open the PR for <ticket>. Style of <repo>#<pr> but about half as long; no Claude co-author or footer. Done when: PR open with real test counts and red-first evidence, and the Claude reviewer has run."
- **Why:** two follow-ups ("make it shorter", "remove generated by claude") cost an amend and a force-push. Both are standing preferences worth stating once (now in CORE.md).

### 2026-10-23 · "I need to run long nighttime jobs, each brainstorming about what each repository does, how are they maintained, … basically everything that I might need"
- **Before:** named the mode (overnight, unattended) and the topics, but not the output location, the proof of quality, the budget per night or the access (Jira, AWS). "Basically everything" left the scope open.
- **After:** "Design overnight jobs that build a local knowledge base for <work> under <path>: repos, maintenance, current team work, Jira, cloud. Done when: each night is a resumable script with a checker stage, and a 2-repo smoke run shows the wrong-claim rate. Access: gh ready, Jira MCP ready, read-only AWS profile <name>. Budget: one 5-hour window per night. Nothing named goes to the brain repo."
- **Why:** Claude supplied the proof (checker wrong-rate) and asked the access/runner batch; the smoke run then showed the real size (102 repos, ~150k tokens each), which split night 1 into two. A budget line up front would have sized it before the first run.


## 2026-10-26 · ticket triage opener
- **Before:** "help me with the review tickets which are sitting in In Review. what are next for them, on my standups team members mention things like deployments and also checking repos for interractnios with the changes which were been done in npm packages."
- **After:** "For my In Review tickets (<KEY-1>, <KEY-2>, <KEY-3>): list what's left before prod for each, and which repos consume the npm package change. Done when each ticket has a next step and an owner; read-only, nothing posted."
- **Why:** "the review tickets" made Claude sweep all 17 team tickets first; naming the keys and the done-line would have gone straight to the 3 that mattered.

## 2026-10-28 · learning artifact on a new protocol
- **Before:** "please elaborate further, what did he mean by mcp replacing APIs, and also explain is simple manner but in greater depth … use gigabrains learning tools to create a learning artifact, I think we already have one called mcp if I am not mistaken, elaborate it in this fashion or create a new /mcp-future"
- **After:** "/teach mcp-future, to the core, backend view. Hook: my lead's demo <artifact link> on the staging connector (read its tool descriptions, don't call tools). Must answer: what MCP replaces vs what it doesn't, use cases, where engineering is going (argued, labelled opinion). Done when check-lesson + check-exam pass and /learn opens it; give me a 10-line answer in chat too."
- **Why:** it named the tool and a fallback name, which was good. But "we already have one called mcp" was a lab, not a lesson, which cost a lookup; and no depth, done-line or staging boundary was given, so Claude had to supply all three.


## 2026-10-29 · launching an unattended batch
- **Before:** "run 1a, I will be gone for 1-2 hours" → (account flagged) → "assume caffenated mode and start running"
- **After:** "Run night 1a from the runbook now, in this session (personal account is OK for code reading; no secret files, no live data). Mac stays awake. Done when the night report shows the wrong-claim rate; if it's over 15%, fix the prompts for the next night but don't launch it."
- **Why:** the first two prompts settled the job and the caffeine question but not the account boundary, which cost a question round; the after-condition ("over 15% → fix, don't launch") was what Claude had to decide alone.

## 2026-10-30 · scope rule for a multi-repo removal
- **Before:** "make changes and build all of the PRs" → (later) "are you sure you are only removing sdk related pieces?" → "only remove pieces concerning to SDK deprecation. nothing else"
- **After:** "Build the PRs. Every hunk must trace to the removal; list anything else you'd tidy as a separate suggestion, don't include it. Done when CI is green and the bot has no blocking comments."
- **Why:** the purity rule arrived after the PRs were pushed, so each repo needed a revert commit and a re-review.

## 2026-11-06 · incident question without expected/actual
- **Before:** "I am a little bit concerned about those changes, why would they break something on staging? did we not make them for deprecated service?"
- **After:** "Expected: revoking SDK policies breaks nothing (service unused). Actual: project create fails on staging since <time>. Changed: auth-v2 migration ran 11-03, log row removed 11-04. I suspect something still calls sdk-session on create; prove or refute with file:line."
- **Why:** the hypothesis was in Giga's head ("it's deprecated"); stating it makes the first step "find the remaining caller", which settled it in one grep.

## 2026-11-06 · cleanup request
- **Before:** "I see a lot of new repos have been spawned around gigabrain… can we spend some time in order to clean up gigabrain a little, so it stays smooth and as sharp as ever, but with less weight to it."
- **After:** "Explain each folder next to gigabrain (one table). Then clean gigabrain: done when kit doctor/selftest/check-library stay green and you show before/after files, lines, MB and always-on tokens. Allowed: delete one-off clones, retire unused library skills, merge brain entries. Ask first: anything in work repos or ~/.claude."
- **Why:** naming the proof and the delete boundary up front would have pre-approved the local-junk deletion that auto mode later blocked, and skipped one question round.

## 2026-11-08 · deployment health check graded on the ladder (rung 1 → 3)
- **Before:** "investigate all 6 deployments on new relic. the metrics the behavior and affect of each one … compare those numbers to normal ones. done when you feel confident that their measurements are stable and all six are ready to be deployed on prod."
- **After:** "Investigate the 6 staging deployments of <date>, read-only, aggregate NRQL only. One subagent per service, each returns: metric | baseline | now | Δ | pass/fail | NRQL. Baseline: same 24 h a week earlier. Stable = error rate ≤ baseline + 0.5 pp, p95 ≤ +10%, memory flat, no new error class; below N rpm the verdict is 'can't tell'. Done when every service has a verdict with a query I can rerun; the prod go/no-go is mine."
- **Why:** "feel confident" asks the model to grade itself; it has no baseline, thresholds, evidence, low-traffic path or split. This prompt became the trigger for the rung gate (habit rung-gate-before-work).
- **Outcome (same session, run as typed):** Claude skipped the gate and set the bar mid-run (3 weekend baselines, control services, nightly-job A/B). Four flags were artefacts before the one real effect (+34 µs per log line) was proven by a local dose-response bench. With the "After" prompt the bands and controls exist before the first query, and the false alarms cost no rounds.

## 2026-11-09 · ticket verdict after a staging test round
- **Before:** "help me with the verdict, list down what went right, so I can attach them to the associated jira ticket. list what needs our attention, do not bring up the details which are not quite checking out … done when you list out what went right, and drop of nonrelated issues"
- **After:** "Draft a Jira comment for <ticket>: ≤ 6 lines, same length as the team's recent verification comments. Scope line (PRs, date, DB changes) + one line per proof (run, result vs baseline <run>). Drop anything that failed the same way in the baseline. Separately, in chat only: what still needs our attention. Snapshot data from <date> is fine. Show me the draft; I post."
- **Why:** the length, the audience and "who posts" arrived over 3 more prompts ("too verbose?", "TaaC only", "add them"). Naming the reader and a line cap would have produced the posted 5-line version first.

## 2026-11-09 · coaching plan with labelled fields
- **Before:** "how could I improve my interactions with you? … baseline is that I want to find a common ground where my time spendage and effort corresponds to my growth … done when you build up a coaching plan or visual lesson … tooling - use as much of visualizations as possible"
- **After:** "Goal: open work prompts at rung 3 by 12-31. Baseline: my opening rungs in the scorecard + prompt log. Budget: ≤ 2 min per prompt + 30 min/week. Deliverable: a /learn lesson with my last 10 prompts plotted, one prompt climbing rung by rung, a per-rung checklist, a 5-prompt grading exam and a week → habit → signal plan. Done when: check-lesson PASS, every rung has an example from my own prompts, milestones match coaching.md. Examples generic; coaching.md changes at /retro."
- **Why:** the labels (baseline / done / tooling) were the right skeleton, a first. But "baseline" held a wish instead of a starting point, the budget had no number, and "plan or lesson" couldn't be checked. Filling each label with something measurable is the step from rung 1 to rung 2.

## 2026-11-09 · merge and monitor a 6-service rollout (rung 1 asks after a rung-3 check)
- **Before:** "could you merge all six? squash and merge" → later "run all the required NR queries to monitor the deployment, if any anomalies are detected right away we shall abort the mission"
- **After:** "Squash-merge the 6 PRs. Before merging, tell me which repos deploy to prod on merge. Abort if 5xx >1% or <service> p95 > <cap> for 10 min, or any service stops sending spans/logs; prove the alarm fires first. Watch until 00:00 UTC; rollback is my call."
- **Why:** "anomaly", the watch length and who aborts were left open, so Claude invented the limits after seeing the data and only tested the alarm at the end. The merge ask didn't know merge = prod deploy for 5 of 6 (no gate); Claude's check surfaced it, Giga then chose "all at once" knowingly.
- **Good:** "how would you rate this approach … on which rung" turned the run into a self-review that produced the reusable, self-tested tool.

## 2026-11-10 · compare public explainer repos with our lesson skills (rung 1)
- **Before:** "are there of some value for us? … done when you investigate these public repos and compare it to our learning approaches. absorb if something beneficial can be added on top of it"
- **After:** "Compare <repos> with skills teach/visual-explainer. Output: one table, repo × (best idea · we have · gap · adopt/skip). Absorb ≤3 rules into teach, uncommitted, HTML-only (no video toolchain). Done when one existing lesson passes check-lesson with the new rules and I see before/after figures."
- **Why:** "done when you investigate" is finished the moment reading starts; "absorb" had no cap or boundary (video deps?). The gate asked 3 questions that the after-version answers in one line.
- **Good:** pasting the search result as source material let both researchers start from named repos instead of searching blind.

## 2026-11-11 · draft a ticket for another team (rung 1)
- **Before:** "help me create the devops ticket. analyze deeply the infrastructure … craft a ticket for devops to tear down the infrastructure so … there is no trace for it remaining"
- **After:** "Draft an OPS-board ticket for the platform team to decommission <service>, in their usual shape (like <their ticket key>): 2–3 lines of context + ≤6 DoD items, their naming, link ours. Only add the start gate and the live look-alike they mustn't touch. Keep the deep inventory in my notes, not in the ticket. Draft only."
- **Why:** "analyze deeply" + "no trace" read as "put the whole inventory in the ticket"; it took two corrections (board/naming/size, then backup details) to reach the team's 6-line shape.
- **Good:** pasting their board screenshot and naming who owns the how ("devopses know what and how") gave the exact size rule in one line.

## 2026-11-12 · post-rollout health check (rung 2, good)
- **Before (as typed):** "check the status for sdk deprecations. is everything merged and deployed? baseline to what it looked like before we started deploying to prod/staging. done when you check the NR and metrics to prove that they are plus or minus within "normal" threshhold (choose a number to associate with normal)."
- **After (rung 3):** same, plus "read-only; save the checks as rerunnable scripts; output = one table per part + a gaps list; anything off-band gets a cause or 'not ours' with evidence".
- **Why it worked:** a named baseline (before the first deploy) and a done-line a script can check; delegating the threshold ("choose a number") was fine because it asked for one number up front, not after the data. Result: 2 scripts, 13 PRs × envs verified, 16 service rows, 5 off-band rows each explained.
- **Contrast, same session:** "update the branch if needed and prepare for deployment" (rung 0) needed the done-line supplied by Claude.

## 2026-11-13 · learning video, slow cut (rung 1)
- **Before:** "create another similar cut. but slow down, keep all the details but explained in adequate and non tangled way. done when you relocclet the whole role and aspect of <service> and reasons why would it need to be migrated to monorepo"
- **After:** "Remake the video slower: 4 parts × ~5–6 min, one idea per scene, recap per part. Done when, after watching, I can (a) draw a review's trip from store to client report from memory and (b) give 3 sourced reasons for the move; end with a 5-question quiz that tests exactly those. Hand me the mp4s in ~/Downloads as <topic>1..N."
- **Why:** "done when you recollect" grades Claude's recall, not Giga's understanding; the length, split and delivery place came from the gate, and the delivery place still needed a later correction ("too much hassle").
- **Good:** "this was better, but the system is so complex" was precise feedback on the first cut: it named what worked and what didn't, so the second cut changed pace, not content.

## 2026-11-16 · plan a migration step (work repo)
- **Before:** "please analyze every past and future 7.5 steps - in accordition with how the migrations were previously done withing <company> come up with solid plan based on numbers test cases or history patterns or existing guidelines and prepare step 7.5 done when you got the plan"
- **After:** "Step 7.5 (config + auth). Before code: a table, one row per decision → playbook rule · precedent commit · measured fit (for a shared module, run our tests against it and give the count). Then pins on the old code, port, mutations. Done when: suite + typecheck green per commit (replay), every pin fails on at least one mutation, and anything kept local cites its failing-test count. Local commits only, no push."
- **Why:** the original named the right evidence sources but its done-line ("when you got the plan") is true as soon as a plan exists. The after version makes "followed precedent" and "no false positives" checkable.
- **Good:** "this is precisely what I am trying to avoid. false positives." named the real bar in one line, and it changed how every later step ran.

## 2026-11-17 · lesson on a deploy pipeline (work repo, rung 1)
- **Before:** "create a visual lesson artifact explaining what this devops ask is … I have a complete chaos in my head … done when you have created sufficient amount of lessons for me to easily grasp these question"
- **After:** "8 slow videos (4–6 min) in ~/Downloads/<folder>, one box of the pipeline each. Every code claim cites file:line and a script rechecks it (N/N). Done when I can answer, without notes: what the old runner did, what the new one does, what the deploy role may touch (by line range), which secrets live where, and who owns each gap."
- **Why:** "sufficient … easily grasp" can't be checked; the gate filled length, split and folder. The missing piece was a recall test of exactly the claims that later turned out wrong.
- **Good:** "where have you seen this permission? how are you sure it exists?" is the best prompt of the session: it asked for the source, not reassurance, and it found a real error in shipped lessons.

## 2026-11-17 · outward PR with a feeling as done-line
- **Before:** "open the PR with up to date, correct description … done when you have the PR … which carries no risks and is likely to be approved"
- **After:** "Open the infra PR for the role change, shaped like the last approved one from our team. Done when: every claim in the body is measured or cited (PRs opened and checked), the policy check + planted faults pass on the pushed head, and one independent reviewer reports 0 blocking. Allowed: commit, push, open PR. Ask first: anything else."
- **Why:** "no risks" and "likely to be approved" can't be checked by a script; precedent shape + 0 blocking findings can, and the second review is what actually found the rollback gap.
- **Before:** "help me add a content upload to <entity>, from admin panel. update and create endpoints. admin or application asking for it should also return its image." (then "leave that part as it is" → "make the name required, and cover optional. per region")
- **After:** "Admin create/update/delete for <entity> (none exist today?): name required and stored per region, optional image cover returned on every GET. Don't touch translations otherwise. Done when: migration up/down/up locally, curl create→cover→rename→delete (409 if in use), admin builds. Shared env ask-first."
- **Why:** the ask assumed create/update existed; the naming model surfaced in three rounds, and "leave that part as it is" contradicted "add create" until rephrased. 2026-11-13.

- **Before:** "check the server, download fails for my client" (then a screenshot, then "he says yesterday it was working", then "is it definitely not caused by us? I need guarantees")
- **After:** "Client's Lutecia.exe fails since this morning: <screenshot>. Expected: a new dated folder, as yesterday. Changed: I sent him new .env files. I suspect the .env or the server. Done when: one-line cause backed by the server's own logs, plus what to tell the client. VPN up, read-only."
- **Why:** the screenshot held the first answer (a `www.` typo) and "worked yesterday" + "I need a guarantee" were the real acceptance bar; arriving one by one they cost ~6 rounds and two walked-back verdicts. 2026-11-18.

## 2026-11-19 · channel post with certainty bar (work repo, good prompt)
- **Before:** "are you absolutely sure of this verdict? … if I post this, I can not unpost later. so I need you to have 100% guarantee with evidence"
- **After (kept, plus one clause):** "Before I post this in the team channel: give each claim a verdict (proven / not proven / wrong) with the evidence (log line, gh output, file:line). Rewrite it with proven claims only. Say what only a future run can prove."
- **Why:** naming irreversibility + "with evidence" made Claude re-check every claim live; one was wrong ("on purpose"), one unproven ("DevOps is handling"). Asking for the per-claim table up front saves the second "is this 100%?" round.
- **Good:** "don't we already have the ssm params?" caught a stale handoff fact with one question from Giga's own memory.

## 2026-11-19 · brain efficiency trim (gigabrain, rung 0 → 2)
- **Before:** "please check our gigabrain. I need the context of it to be revaluated. whether its large or acceptible."
- **After:** "Measure gigabrain's always-loaded context on this machine (startup + per-prompt hook) with bin/budget.py and a history replay. Done when: one table per source with tokens/session vs baseline; acceptable = ≤5% of the window. Read-only; I decide every cut. Model-run checks ≤ $5, stop on a setup failure."
- **Why:** "large or acceptable" had no number, so Claude had to ask for the threshold and the scope. The third prompt added baseline + "test after each step" (rung 2) but no target number, and no cost cap, so a broken eval run spent ~$4 before anyone looked.

## 2026-11-20 · investigation done-line that presupposed the answer (work repo, rung 2)
- **Before:** "done when you have numerable evidence and testable proof that prod async task lambdas could indeed suffer from leaving the execution on 6 second and could benefit if its risen up to 60"
- **After:** "Find what causes the prod timeouts, per job. Done when every timeout is attributed to a job with numbers, and a rerunnable check shows **whether** raising to 60 s fixes each group, either way. Aggregates only; I run anything that reads log text."
- **Why:** the done-line asked to prove a hypothesis, which invites confirming it. The breakdown showed 97% of timeouts could not be fixed by 60 s (a server-side query limit). Good parts kept: numbers, testable proof, and the explicit "worth mentioning?" framing.

## 2026-11-20 · bulk skill restyle (gigabrain, rung 2 → 3)
- **Before:** "done when you have successfully revised and adjusted all of gigabrain repository according to [the other team's] chosen stylistics"
- **After:** "Restyle global skills + agents to a style guide derived from their skills (own words, no names). Done when skill-lint shows 0 FAIL, trigger + intent evals score no lower than today's baseline, and the new skill's dry run on a real step returns ≥ 3 cited cases. Library skills: lint only. Leave uncommitted."
- **Why:** "successfully revised" can't be checked by a script; the rewrite names the lint, the eval baseline, the excluded scope and who commits. Good part kept: the goal ("understanding, coding, evaluating, proofing, analysis and reviews") and a named baseline to learn from.

## 2026-11-20 · stack a branch on a teammate's open PR (work repo, rung 0 → 2)
- **Before:** "stack on it, even if we will have to change it for some reasons in future, if it gives a fuller picture"
- **After:** "Stack my branch on the PR head, keep a backup ref. Done when every step commit is replayed with identical service tree, message and author; lockfile conflicts regenerated, not hand-merged; the step gate is green on the new head, and the repo-wide test count rises only by the PR's own tests. Local only, no push."
- **Why:** the decision and its trade-off were clear, but nothing said what proves the stack is safe; Claude had to write the bar (per-step hash identity, lock package set, baseline delta 3518 → 4098 = +577 +3). Good part kept: accepting the re-stack cost up front ("even if we will have to change it").

## 2026-11-24 · amend every review finding (work repo, rung 0 → 2)
- **Before:** "allright, do it, ammend all the points reviews have found"
- **After:** "Amend every finding in the verdict file. Done when each finding has a row: fixed (commit or description diff) or skipped with a reason; tests and the step gate rerun green before each push; descriptions checked unchanged remotely before each edit. Ask before filing any new ticket."
- **Why:** the verdict file carried the list, but nothing named what "amended" means or where the boundary was; filing a follow-up ticket (outward) was left to Claude's judgment. Good part kept: a prior verdict file as the single source of findings.

### 2026-11-24 — "why is my wait time high" (metric diagnosis)
- **Before:** "how can I reduce that orange time? I am definatelly sure those are because of my nighttime sessions, where I leave the claude open and it idles. could you help me measure it? and possibly help me mitigate it?"
- **After:** "Measure my lone-wait minutes from local transcripts, split night 23–08 vs day. Done when the split is within 20% of the chart's hours, or it says why it can't match; then propose fixes for whichever bucket holds most, and change no settings until I OK them."
- **Why:** asking to measure before fixing was the right move: the "definitely sure" cause was wrong (0 orange minutes during sleep), and a fix aimed at idle sessions would have changed nothing. Missing pieces: a number to hit and a can't-match path. The gate added both.

## 2026-11-24 · "simpler" without a number
- **Before:** "sharpen up the lesson you have generated, make it simpler, and use visualizations is possible"
- **After:** "Cut the lesson's prose by a third, open every section with a figure, keep every cited source line; show a before/after table from one script."
- **Why:** "simpler" had no bar, so a gate and a question batch were needed to invent one. Naming the cut, the structure rule and the thing that must not shrink (unique sources) makes the prompt checkable on its own. See [[measure-simplify-with-a-script]].

## 2026-11-25 · "more plain" without a number (2nd time)
- **Before:** "please resharpen the lessons, make them more plain, and simple to understand, while adhering to all the requirements given"
- **After:** "Rewrite the 3 videos plainer, same requirements. Done when check.py also passes: every narration line ≤ 20 words (avg ≤ 14), ≤ 4 boxes per scene, every jargon term explained on first use; old versions archived."
- **Why:** same gap as 11-24: "plain" had no measure, so the gate had to invent one. The good part, "adhering to all the requirements given", kept the old bar in one phrase. See [[measure-simplify-with-a-script]].

## 2026-11-25 · "check whether they are still valid" with no PR list
- **Before:** "analyze the PRs for now, check whether they are still valid, use t-review and other reviewer skills"
- **After:** "Check PRs <list>: still valid = 0 behind base, CI green except known blockers, 0 open threads, 0 blocker/high from reviewer + intent-reviewer. Read-only; chat table."
- **Why:** "the PRs" relied on memory (one listed PR had been merged a month earlier) and "valid" had no test, so a gate and a 3-question batch had to supply both. Naming the PRs and what "valid" means makes it scriptable.

## 2026-11-25 · "if something is missing, add them in"
- **Before:** "please take a closer look at the lessons, and if something is missing, add them in. done when you have enriched all the existing lessons with the missing content."
- **After:** "Gap-check the 4 lessons against the code (every route, handler, config, test). Done when each gap maps to a scene, check.py passes with every new cite, each video ≤ 5 min (code depth in a new part), and Downloads is refreshed. Read-only on repos."
- **Why:** "missing" had no reference to compare against, and "enriched" is true after one added line. Naming the source to compare with (the code), the length cap and the check made it scriptable; the length question was the one that changed the plan (a 5th video instead of 7-min parts).

## 2026-11-26 · "check this password field against the manager entry"
- **Before:** "can we check this password field against [the password-manager entry for the vendor key]? mark in mind that NOTHING SHOULD LEAK" (with the encrypted DB row pasted in).
- **After:** "Does the password-manager entry for the vendor key still work, and does it matter for this ticket? Prove it with an HTTP status code only; no value, ciphertext or row may enter the transcript; I run anything that touches the secret in my own terminal."
- **Why:** the ask named a method (compare) instead of the decision; equality needed a decrypt the account rightly lacks, which cost two rounds. Asking "does it still work" got the same practical answer in one status code, and leaving the row out of the prompt kept the ciphertext out of the transcript.

## 2026-11-26 · "two, very simple yet full fledged video lessons"
- **Before:** "please create two, very simple yet full fledged video lessons, explaining each. make sure the visualization is prioritized as I am a visual learner"
- **After:** "Make two narrated videos (~5 min each) with the video engine, one per skill doc (sync flow; storage tables). Done when: every name in each doc appears in a scene (script-checked), frames viewed, no secret values; local only."
- **Why:** "video" was not pinned to the format already proven, so the gate offered (and Giga accepted) a page with a Play button instead. "Full fledged" and "make sure" are feelings; a coverage script and a length make them checkable.

### 2026-11-30 — a permission ask, proven before sending
- **Before:** "I do not want to end up with the ticket with overscoping the permissions asked, or again underdetecting the ones which are needed. baseline the older precedense, AWS infra itself, and all the repos … done when you have figured out the pattern … and the length of all permissions it needs."
- **After:** "Baseline: what siblings are granted, plus CloudTrail of the last successful deploy of this stack. Done when every permission in the diff maps to an observed call or a schema handler, every observed call is allowed in `iam simulate-custom-policy` while master reproduces the failure, and anything not observable is listed. Read-only AWS; PR draft local until I OK."
- **Why:** both bounds (over/under) were named, which is good, but "figured out the pattern" is true once a theory exists. The live proof (trail + simulator) only arrived two prompts later via "can we not check this part?"; naming it up front would have skipped one full review round.

### 2026-12-01 — "investigate this ticket in depth"
- **Before:** "use fable model, to analyze in depth this ticket. a lot has changed since that day, so this might be needing a full scale investigation."
- **After:** "Re-check every claim in the ticket against today (still true / changed / wrong, with evidence), list what changed since filing, and answer first: is it still worth doing? Done when: claim table + keep/park/close recommendation + revised draft. Read-only; aggregate New Relic only; I decide the Jira text."
- **Why:** the real question ("is this ticket even necessary?") came three prompts later, after a full rewrite with 8 decisions. Putting "is it still worth it" in the first ask would have gone straight to "park it at Low".

### 2026-12-09 — chained status ask
- **Before:** "if bamboo check confirmed, let us check what archieval ticket doing for async tasks"
- **After:** "Check the nightly job ran from its new trigger (invocations ≥ 1, errors, duration vs timeout; CloudWatch read-only), then read the archive ticket and the repo (status, assignee, archived flag, live deploy workflow). Done when: one table, plus whether the ticket's own conditions are met. No Jira writes; I send any message."
- **Why:** the gate's question batch was rejected because Giga's real question ("how did the last run go?") wasn't in the prompt. Naming the metric and asking "are its conditions met" would also have caught the ticket's "wait for the weekly run" gate before a draft said "clear to go".

### 2026-12-12 — "go ahead, make the changes"
- **Before:** "go ahead, make the changes. follow the plan, which should prioritize safety of our removal, only those which were not used, should be gone. and also adhering to the ask which came from the reviewer"
- **After:** "Build the plan in plans/<ticket>/remove-unused.md. Done when: tests/typecheck/lint green incl. the sibling services, both guards red-first, template diff = only the listed removals, offline changeset = the expected list. Local commit only; I OK the push."
- **Why:** the intent ("only the unused ones, safety first") was right and the plan file already held the done-line; pointing at it ("done = the plan's Done-when") makes the prompt checkable in one line instead of re-stating values.

## 2026-12-15 · outside research scan
- **Before:** "use fable to analyze what is happening outside the project, what are some of the good public findings or repos for investment … help me plan what could be found imported and implanted in gigabrain … or even possible startup idea or a pet projects"
- **After:** "Fable scan, 4 tracks (gigabrain imports vs the current brain/library baseline; pet projects at ≤5h/week with first $ within 90 days; 2 startup ideas each with the case against; market signals), then an adversarial verify pass. Exclude QA-adjacent ideas. Done when each kept item has a link, effort, lift test or 2-week kill test, and every number is marked verified or self-reported. Output: library/candidates + an inbox memo."
- **Why:** the intent and the budget were clear, but the money goal, the employer boundary and the output shape were missing. Those three answers were what made the verify pass able to kill things.

## 2026-12-15 · prompt-rewrite engine
- **Before:** "build the daily score in the status line"
- **After:** "Add a coach score to the status line from signals.jsonl: yesterday + today, rung typed→yours, r2+ %, open/blk/skip; append to the existing line. Done when a fixture selftest checks exact numbers, an empty/broken log doesn't crash, < 50 ms; gigabrain only, no commit."
- **Why:** the window, the metrics and what happens to the current status line were the three decisions only Giga could make. A test on sample rows made "done" something a script can check.

### 2026-12-15 — merge an approved PR
- **Before:** "it is approved already. could we merge it?" … later "can this be merged? all good to go? try again resend"
- **After:** "Merge <PR> (squash) when CI is green and the branch is up to date; stop and show me if anything fails or the approval is dismissed. Then check prod 30 min after the deploy."
- **Why:** four round trips went to "not yet" (CI running, then BEHIND). A conditional instruction with a stop rule lets the wait happen without Giga.

### 2026-12-16 — deep ticket analysis
- Before: "analyze this ticket in depth … baseline all the similar work … done when you have come up with provable and solid components"
- After: "Analyze <ticket>, read-only. Output plans/<ticket>/ANALYSIS.md: requirements trace, blast radius with file:line, precedent, components each with a proof that can fail, a can't-tell list naming who decides. Split: 2 background agents (blast radius, precedent), then a challenger. Done when check.sh passes (every requirement → ≥1 component, every component has proof + citation)."
- Why: "solid components" isn't checkable; the rewrite gave a file shape a script could check, which caught the plan's gaps before Giga read it.

### 2026-12-19 — learning plan for all of AI
- Before: "I wish to understand everything around AI … help me with this vast context, with generating video lessons … done when you have prepared such a solid and intensive plan … also bring up the timeline"
- After: "Build an AI curriculum for an app/backend engineer, 1.5–2 h weekdays, visual-first math, reuse my existing AI lessons. Done when: a curriculum page with a pass-checked lab per week, one pilot video in my Downloads style, one `claude` command per parallel track with a fixed output contract and a `check-week` script, and a timeline with milestones. Labs on my personal key only."
- Why: "solid and intensive" can't be checked; the rewrite turned it into four artifacts a script could verify, and the per-week checker later caught both a missing piece and a checker bug.

### 2026-12-21 — "check the tray for the latest findings"
- Before: "check the team tray. <lead> was supposed to add new bugs and findings. check for the latest ones, and list them down with priorities"
- After: "List the team board's issues <lead> filed since <date>, label security, grouped by priority. For each: owner team from the ticket text, live assignee, status. Done when every row's owner and assignee are read from the ticket, not inferred; mark our team's ones."
- Why: with no owner or window, 87 rows came back and two later suggestions (tickets "unassigned", findings "ours") went out before being checked; naming owner + assignee in the done-line puts that check first.
## 2026-11-20 · money feature with "done when you implement it"
- **Before:** "help me add a configurable number for content creators earnings … configured by super admin … percentage configurable per content creator … in the list … either 'no' or that percentage … done when you successfully implement these changes"
- **After:** "Per-creator earnings %, SUPER_ADMIN only, default 50. On each paid lesson purchase record the creator's share (ledger, not coins) in the same transaction. List shows 'no' or 'N%'. Done when: migration up/down/up local; a 100-coin lesson at 30% writes 30 coins / €3.00; bulk, owned, self-purchase and non-creator cases write the right rows; ADMIN setting % gets 403; core tsc/eslint + admin build clean. Working tree only; reviewer in background."
- **Why:** the rule set was well described (who sets it, the default question, the list display), but the done-line was "implemented". Payout form (ledger vs coins) and default were the two real decisions; both had to be asked for.

## 2026-12-07 · second-hand "field is missing" report
- **Before:** "check /api/v1/my-channel, the front is saying that the views are not comming" (asked four times in different forms over the session)
- **After:** "Frontend says `viewsCount` is missing from GET /my-channel on staging. Here's their raw response: <json>. Done when: the field's path in that JSON is named, or the cause (env / array / falsy 0) is shown with the deployed commit."
- **Why:** the code and data were fine every time. Without the raw response and the environment, each round re-proved the backend and the report stayed open.

## 2026-12-13 · mechanism named instead of the goal
- **Before:** "I need an upload mechanism that … uploads the content in chunks … index file … presigned URLs … my devops linked hls.js. analyze everything and come up with a solid and bulletproof plan" (the real goal, "the player pre-caches some chunks to pre-play", came two prompts later)
- **After:** "Goal: the next video in the feed starts instantly on mobile and in admin. My guess at how: chunked storage + an index (devops suggests HLS / hls.js). Check that guess against what the RN players and our stack can do, then plan. Done when: each step has a proof and the riskiest assumption is tested first."
- **Why:** the plan was built around the named mechanism (upload chunking + signed URLs), so the decisive constraint (no RN player disk-caches HLS on iOS, so pre-play means pre-buffering) surfaced late and the plan was rewritten. Goal first lets the analysis pick the mechanism.

## 2026-12-20 · stack advice with no limits
- **Before:** "look at two files … I need a solid plan on which technologies to build it, and where to deploy … cheap … I was thinking nestjs + react/nextjs and postgres. and another admin panel on react."
- **After:** "Plan only, no code: stack + hosting for a small e-shop (mockup + logo in this folder). Limits: under $20/month, one developer, launch by <date>, no online payments in v1, deploy everything together. Done when: PLAN.md names each choice with the rejected alternative, a monthly cost table, and open decisions."
- **Why:** budget, deploy shape ("everything together"), and "no payments" each arrived as a separate follow-up, so hosting was rewritten three times (App Platform → droplet + Cloudflare → droplet-only with Cloudflare later).

### 2026-12-21 · work repo · two-cover upload
- **Before:** "help me with the uploads for courses. only for the cover, now it should be 2 covers … both uploads should be like twins … older contracts should not break … covers: {landscape:url, portrait:url}."
- **After:** "Add a portrait cover next to the existing course cover (existing = landscape, keep `cover` unchanged). Response adds `covers: {landscape, portrait}` on every course response; portrait nullable. Scope: backend + admin form. Done when: migration up/down/up locally, every course response shows `covers`, an old payload without the new field still works, admin build passes. Ask first before any staging write."
- **Why:** the contract was clear, but "add another" vs "two new fields" was ambiguous (cover = landscape?), and env/proof were missing, so the first round was spent on the gate. The contract-first wording (old field untouched, new object added) was the strong part: keep it.

## 2026-12-21 · side project · visual tweaks
- **Before:** "use the capital letters for the menu items. Also make the language switch a little bit smaller and put it somewhere else … put it on top layer, the red layer. I don't know, make it fit somehow … remove the underline … make the main headline text just a little bit smaller, maybe 2 pixels or 4 pixels."
- **After:** "Four header tweaks: menu uppercase, no active underline, language switch ~2/3 size moved into the top bar on every breakpoint, hero h1 −4px. Done when screenshots at 1440 (ka+en) and 360/390 show nothing overflowing and smoke still passes."
- **Why:** the ask was already concrete (rung 1); the missing piece was the overflow bar. Moving things in a tight mobile header broke the 360 px layout once this session; naming 360 in the done-line makes that check part of the request, not a discovery.

## 2026-12-25 · side project · "is it ready to deploy?"
- **Before:** "do we have everything tied up? everything ready to be deployed?" (later: "I need some proofs to have that our deployment will be smooth")
- **After:** "Prove this site can run on one cloud server within 48 hours. Rehearse locally on the target OS and database versions with the real dump. Done when: payment tests pass, a restore matches by checksum, and you list what only client IT can unblock. Create nothing in the cloud without my yes."
- **Why:** the target, deadline and temporary nature arrived three prompts later and changed the plan. Asking for proof produced the replica rehearsal, the most useful evidence of the session.

## 2026-11-20 · client project · "a solid way to run it locally"
- **Before:** "I need to have a solid way run the local environment for this whole flow … something like a localstack or local setup … the injestion should work for it as well, at least once demand or temporarily, or all the time."
- **After:** "Build a local stack for the whole flow, no AWS account. Done when: one command starts it, a recorded sample shows up in the UI without VPN, and one real run's row counts equal the exporter's summary. New repo; leave the exporter's current output unchanged. I'll turn on the VPN for the real run."
- **Why:** goal and run modes were clear; "solid" can't be checked. Naming the real run and who enables the VPN would have closed the one step that is still open five weeks later.

### 2026-12-23 — "run it … make it a little bit faster to end-to-end test"
- Before: "run it. Please monitor the deployment on staging, and also could we make it a little bit faster to end-to-end test everything on staging so I can put out the reviews on the channel?"
- After: "Watch the staging deploy of <run> until success on <sha>. Then cut the staging test list to what only staging can prove; say which checks move to 'unit tests only' and why. Done when I have ≤3 steps to run and a review message I can post."
- Why: "faster" with no floor left Claude to choose what to drop; naming "what only staging can prove" would have surfaced an hour earlier that the outside-in negative tests could not reach the service at all.

### 2026-12-24 — "Watch it, monitor the whole process"
- Before: "Staging deployment has been approved. Watch it, monitor the whole process. Tell me when it's ready. Tell me when we are ready to proceed."
- After: "Staging deploy approved. Watch it until <sha> is live and serving traffic with 0 server errors. Then give me the staging checks as a table (input, expected, where to click, read from the UI code). Done when each check has a screenshot or a log status; then update the PR description."
- Why: "ready to proceed" left the next steps for later prompts. The click path, the missing third check and the PR update each took an extra round.

### 2026-12-24 — "glue a solid plan for our further investigation and PR creation"
- Before: "Where do we stand with this investigation? I need to have in-depth plan … so we are not doing any work which is obsolete or done elsewhere … glue a solid plan for our further investigation and PR creation."
- After: "For <ticket>: map each problem line to the fix line that answers it, and to the open PR if one exists. Done when every fix line is marked build / already built (PR link) / obsolete (reason), and I have the ordered steps that are left for me. Code reading only."
- Why: the fix PR already existed from a teammate. Asking for "already built" as a possible answer would have given "nothing to build, six rollout steps left" in one round instead of four follow-ups ("is the PR enough?", "what's the verdict?", "what was left for me?").

### 2026-12-24 — "show me as an artifact I can show and share to my friend"
- Before: "Help me create a course which will be consisted with the video lessons … Done when you have generated and shown me as an artifact I can show and share to my friend."
- After: "Build day 1 of a 30-day course, then stop for my OK. My friend has no account: done when the link opens in a private window without a login, the video plays with sound on a phone, and the day has exercises and a 10-question test. New lessons must appear at the same link."
- Why: the friend's access decided the host and format, but came up only after delivery ("why does he need to sign in?"). Claude's gate should have asked it.

### 2026-12-24 — "the text could be done a little bit more intriguing"
- Before: "the text could be done a little bit more intriguing, I would say, and more relevance to the One Ring. Also, the paintings could be a little bit more sharper. Could you try it?"
- After: "Make version 2 of the short. Keep the pace, look and captions of version 1. Change the story: open with 'Did you know Tolkien's ring was not the first?', tell the old legend in order, then list 3 resemblances. Show me the script first. Done when I have approved the script and I like the video more than version 1."
- Why: "intriguing" can mean many things, and nothing said what to keep. The example opening line came only after the version was built; in the first prompt it would have saved a full version. Claude's gate should have shown a script too.

### 2026-12-25 — "I don't want those 2 mixed up. But I really like the experience to be saved"
- Before: "Do I need to retro this session and write 2 kind of approaches for each? Because I don't want those 2 mixed up. But I really like the experience to be saved."
- After: "Save how we made this video so that a new session can make the next one. One part shared, one part per channel. Done when a fresh session that reads only those files writes a script in the right style and can start production without touching the first video's files."
- Why: the goal and the limit (saved, not mixed) were already clear, and that shaped the answer. The missing part was the test. Adding it exposed the wrong end card and the missing folders before the second project started.

### 2026-12-25 — "Remove all the tests … make the build as lightweight as we can"
- Before: "Remove, yes. Remove all the tests. Since we are already approaching to the finish, we can clean up as much as we can to make the build as lightweight as we can."
- After: "Delete the test orders and test products from my local database; keep the test scripts. Then make the Docker images smaller without changing features. Back up first. Done when you show me sizes before and after and the smoke test still passes."
- Why: "tests" could mean the data or the scripts, and there was no git history to undo a wrong guess. The scripts were never in the build, so deleting them would have saved nothing and removed the only automatic check on orders.

### 2026-12-26 — "Tell me how to purchase, rent a droplet and what size"
- Before: "Tell me how to purchase, rent a droplet and what size of the droplet would be appropriate. I do not want to overbuy something, but at the same time I do not want to completely bloat the server."
- After: "Put the shop live on one server. Everything together, including photo storage and backups, may cost at most $15 a month. Measure memory use first, then pick the size. Done when the shop and admin open over HTTPS on the real domain, a photo uploaded in the admin shows in the shop, and I have a table of monthly costs."
- Why: "do not overbuy" had no number, so storage was designed around a $5/month plan and changed halfway through. The photo test in the done-line is also the one check still open at the end.

### 2026-12-27 — "Could you add 4 more lessons to that course?"
- Before: "There's one lesson only that we added. Could you add 4 more lessons to that course? And I am expecting that the guy that has the link for it will automatically see next 4 lessons."
- After: "Add days 2–30 to the English course, same flow as day 1. Build 2–5 first, then the rest. Check now that you can update my friend's page <link>; if not, tell me which login you need before you start. Done when that link shows 30 lessons in a private window, every lesson passes the phone and desktop checks, and you list what no person has checked."
- Why: naming what the friend must see was a strong done-line. The full size (30, not 5) came in a second prompt, and the link and its account were settled late, so the publish waited for a login switch at the end.
### 2026-12-28 — "If you can evaluate this fix as solid … just deploy it"
- Before: "compare, then they are identical to my eyes. If you can evaluate this fix as solid and without any major risks associated with it, just deploy it, whatever makes it faster."
- After: "The lighter video is approved. Build the final slider and deploy it only if: arrows come at least 3 s sooner on computer and phone, every video is ready when they appear, clicks forward and back play within 0.5 s, and undo is one command. If one fails, do not deploy; show me the numbers."
- Why: the condition was good and it did stop two bad versions. But "whatever makes it faster" pointed at the 3 s version, which was fast only because it skipped the check. Naming the click limit makes the right version win.

### 2026-12-28: "Please help me understand whether this is possible, and if it is, we should do it"
- Before: "All we need to do is to restore the data for the past couple of days that we have lost … in very precise manner, so we do not break anything … if it is, we should do it, because that woman is one of the customers that are waiting."
- After: "Restore the missing days into the live database. Rehearse on a copy first, with an undo. Before the live import, tell me what staff can click the moment the rows appear, and give me the message for them. Done when counts and totals match the old backup, existing orders are unchanged, and the waiting customer has exactly one order."
- Why: the goal, the reason and the care were clear, and the import itself was right. "Exactly one order" was the real result, and it was in nobody's done-line: staff clicked both of the customer's payments 11 minutes later.

### 2026-12-29: "make the charts a little bit more appealing to the eyes"
- Before: "Could you make 2 languages? … Georgian language should be the higher priority. And also try to make the charts a little bit more appealing to the eyes, easy to spot, easy to understand … Keep it minimalistic … I need it to look professional."
- After: "Georgian first, English by a switch. Make it look like <link or picture of a page I like>. In 5 seconds on my phone I must see today's sales, orders and visitors, and what got worse. Find free skills for it, show me one table, import after my yes. Done when I see pictures for phone and computer in both languages and I have read the Georgian text."
- Why: the priority and "minimalistic" were useful. "Appealing" cannot be checked, but one example page and a 5-second question can.

### 2026-12-29 — "let us construct the video, and I'll review it alltogether"
- Before: "let us construct the video, and I'll review it alltogether"
- After: "Build the second video from this script. Keep from the first one: a famous name in the first sentence and one main line. All pictures must be new. Done when it passes those three and the usual checks; then I review the whole thing."
- Why: the three limits arrived only after version 1 was finished, and cost a full rebuild. The feedback prompt that followed was a model one: three numbered problems, each with its reason, and a done-line. It gave an approved version in one round. Claude should also have checked the script against its own notes, where two of the three were already written.

### 2026-12-31: "deployed, watch the production deployment, and tell me the numbers"
- Before: "deployed, watch the production deployment, and tell me the numbers, deviations of the charts, if any, arises."
- After: "I merged it. First check that production really has the new version. Then watch it until 30 minutes after the deploy ends: errors, p95, p99 and traffic, against the hour before and the last deploy. Tell me at once if something leaves its range, and finish with one verdict and what you could not check."
- Why: asking for numbers *and* deviations was a good output line. But "deployed" was really "merged": production was still waiting for an approval. An end time and a baseline were missing, so Claude had to pick both.

### 2026-12-30: "first challenge the requirements of the ticket"
- Before: "challenge the requirements of the ticket, because … we have created those security tickets in kind of condition of a shock … might be already resolved … if you still find this relevant, let's work on it."
- After: "Check each claim in this ticket against today's code, production counts and related tickets. Give me a table: claim, what you found, still needed or not. If the core is still needed, finish it. Done when staging shows the new log line and no token, and you have named what I must do by hand."
- Why: this was the best prompt of the session. It gave a reason to doubt and a condition to continue, and half of the ticket turned out to be out of date. The missing part was what "finished" looks like on staging, which later took most of the back-and-forth.

### 2026-12-31: "then let's merge it"
- Before: "Is this PR risk-free … What would happen at worst? If it's certain that our actions are smooth … then let's merge it. Otherwise … just tell me."
- After: "What is the worst that can happen if this goes live now? Give me each risk, how likely it is, and what you could not check. If nothing serious is left, give me the merge link. I click it, then you watch the deploy."
- Why: asking for the worst case before merging was the strong part. "Let's" left open who clicks, and Claude merged it. The mistake was Claude's, because a merge needs an explicit owner, but three words ("I click it") close the gap.

### 2026-12-31: "We need to be 100% bulletproof sure"
- Before: "need to know … 100% bulletproof sure … We are not allowed to [break] this up … proofs in numbers."
- After: "Prove the new payment method on a copy that matches the live server. Done when: at least 500 random checkouts give exactly one order per paid one and none for the rest, the old bank's messages are unchanged, undo is rehearsed, and you list what cannot be proven without real money."
- Why: "proofs in numbers" was the strongest phrase of the session: it led to the mass test and exposed that the copy ran the code differently from the live server. Naming the number and the unprovable part up front would have brought both before the first "ready".

### 2027-01-02: A whole unattended day on a course
- **Before:** "Keep updating it again and again, until you have something which is cutting edge … Done when you have made multiple adjustments to the course throughout this one day I am absent in." (rung 0–1: the done-line counts edits, not quality)
- **After:** "Upgrade the AI course while I am away until 17:00 tomorrow. Done when an independent reviewer, judging as a staff engineer who hires, says they would recommend it, every lesson passes the checks, and no saved progress is lost (a test proves it). Report at 09:00 and at 16:00 with before/after numbers. Private, no commits, no purchases."
- **Why:** "multiple adjustments" was met after the first hour. The real bar ("recommend to top engineers") was in the prompt but not in the done-line; the reviewer who finally applied it came late and named the missing module. Fixed report times would also have turned the idle night into a planned round.
