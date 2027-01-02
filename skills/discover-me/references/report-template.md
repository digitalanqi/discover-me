# Report template

Fill every section. Keep it short enough to read in five minutes. Write in the owner's language.

```markdown
# discover-me report: <site>

Date: <date>. Scope: <pages reviewed>. Edited copy: <path>. Published: no.

## Summary
<Three sentences: where the site stood, what changed, what remains.>

## Targets (from the owner)
- Found by: ...
- Wanted: ...
- Not wanted (asked after the first mirror read): ...

## Audit score
<Paste the output of `audit.py compare before.json after.json`.>

## Mirror read, before and after
| What the reader named | Before | After | Target? |
|---|---|---|---|

Inconsistencies found: <n> before, <n> after.
Unverifiable claims: <n> before, <n> after.

## What changed
| File | Change | Reason |
|---|---|---|

## Not changed, on purpose
<Design, body copy, anything the owner asked to keep.>

## Still open
- Needs a fact from the owner: ...
- Needs the owner to act off-site: ...

## What this report does not claim
The scores describe how reachable and verifiable the site is for an agent.
They do not predict ranking, traffic, or whether the owner will be recommended.
```
