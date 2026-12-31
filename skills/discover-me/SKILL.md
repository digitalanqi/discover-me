---
name: discover-me
description: Audits and improves a personal site or portfolio so that AI agents (recruiter agents, ChatGPT, Claude, Perplexity and similar) can find, read and verify the person behind it. Asks which roles the owner wants to be found for, runs an independent mirror read, scores the site with a script, proposes design-preserving edits that are applied only with consent, then reports before and after scores. Use when the user mentions GEO, AI search visibility, being found by a recruiter's agent, or wants a portfolio, CV site or personal homepage checked for AI readability.
---

# discover-me

Help one person's site answer the question an agent is asked on someone else's behalf: "find me people who fit this role, and tell me why."

Two stages decide the outcome, and they are scored separately:

- **Discovery**: can the agent find the site at all? Mostly decided off-site (search indexing, LinkedIn, GitHub, mentions by others).
- **Verification**: once found, can the agent confirm who this is, what they did themselves, and how to reach them, from plain text? Mostly decided on-site. This is where this skill does most of its work.

Reply in the user's language. Never promise ranking, traffic or interviews.

## Workflow

Do the steps in order. Do not edit anything before step 5.

### 1. Intake: what does the owner want?

Ask, in one short round:

1. Which roles do you want to be found for? (2 to 4 titles, as a recruiter would type them.)
2. Which roles do you not want to be matched to?
3. Location, language or company-stage preferences that should be findable.
4. What must not change (design, tone, specific pages) and what must stay private (customer names, numbers).
5. Is this your own site? If it belongs to someone else, confirm that the owner agreed.

Record the answers. They are the target for everything that follows.

### 2. Mirror read: what does an agent actually see?

Export what a fetcher without JavaScript reads:

```bash
python3 scripts/audit.py text <url-or-folder> --out /tmp/discover-me-text
```

Give those text files to a reader that has **not** seen the intake answers: a fresh subagent if you can start one, otherwise a new session. Use the prompt in [references/mirror-read.md](references/mirror-read.md) unchanged. The reader must not know the target roles, or the result only repeats them.

### 3. Technical audit

```bash
python3 scripts/audit.py audit <url-or-folder> --json before.json --md before.md
```

Works on a live URL or a local folder. The checks and their fixes are explained in [references/checklist.md](references/checklist.md), together with manual checks the script cannot do (off-site profiles, PDF CVs, search engine registration, host settings).

If a `private/` folder exists beside this file, read `private/README.md` now and follow it. It holds optional extensions that are not part of the public release.

### 4. Gap table and proposal

Compare the intake targets with the mirror read:

| Situation | Meaning | Action |
|---|---|---|
| Wanted, and the reader saw it | aligned | leave alone |
| Wanted, reader did not see it | evidence missing or unstated | main work |
| Not mentioned, reader saw it | possible new direction | ask the owner |
| Not wanted, reader saw it | positioning drift | tone down |

Then present, in this order: the gap table, the inconsistencies and unverifiable claims the reader found, the audit score with failed checks, and a short list of proposed edits. For each edit state what changes, where, and why. Mark every statement that needs a fact only the owner knows.

Treat inconsistencies (dates, titles, names, numbers that differ between pages) as the first priority. An agent that catches one discounts everything else.

### 5. Edit, with consent

Follow [references/edit-rules.md](references/edit-rules.md). In short:

- Change only what the owner approved, one group of edits at a time.
- Work on a copy. Do not publish; the owner publishes.
- Keep the design, layout and voice. Prefer `<head>`, structured data, robots.txt and sitemap.xml over rewriting body copy.
- Never invent facts, numbers, titles, awards or endorsements. Ask.
- No hidden text, no instructions aimed at agents, no different content for bots and people.

### 6. Re-score and report

```bash
python3 scripts/audit.py audit <url-or-folder> --json after.json
python3 scripts/audit.py compare before.json after.json
```

Repeat the mirror read on the edited copy with a fresh reader. Deliver the report using [references/report-template.md](references/report-template.md): score before and after, gap table before and after, what changed, what is still open, and what only the owner can do off-site.

## Notes on judgement

- A high audit score means the site is reachable and verifiable. It does not mean the person will be recommended.
- Structured data helps only when the same facts are visible on the page.
- A dedicated page per piece of work, written as problem, own contribution, result, does more than any metadata.
- Do not add FAQ blocks, keyword lists or an `llms.txt` as a substitute for content. They are harmless at best.
- If the owner hesitates about publishing something, leave it out.
