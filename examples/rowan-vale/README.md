# Example: Rowan Vale

Rowan Vale is a fictional product designer. Nothing here describes a real person, company or site.

- [`before/`](before): the portfolio as first built. It looks fine in a browser, but all of its text is drawn by JavaScript.
- [`after/`](after): the same design after a discover-me pass.

![The example portfolio home page](screenshot.png)

Both versions look like this in a browser. What an agent reads from the home page is different:

| | Before | After |
|---|---|---|
| Title | `Home` | `Rowan Vale · Senior Product Designer at Northwind Health` |
| Description | none | who Rowan is, where, and what the site contains |
| Body text | empty | the full page, from the headline to the contact address |

## Targets (from the owner)

- Found by: founders and recruiters at health companies.
- Wanted: senior or lead product designer, health or other regulated fields, Europe or remote.
- Not wanted: visual or brand design roles.

## Audit score

The table below is the unedited output of:

```bash
python3 skills/discover-me/scripts/audit.py compare examples/rowan-vale/before.json examples/rowan-vale/after.json
```

**Score: 12 → 100 (of 100)**

| Area | Before | After |
|---|---|---|
| Access: can agents reach the site | 8 / 25 | 25 / 25 |
| Identity: who this is, in machine-readable form | 0 / 25 | 25 / 25 |
| Readable: is the content there without JavaScript | 4 / 25 | 25 / 25 |
| Proof and contact: can claims be checked and the person reached | 0 / 25 | 25 / 25 |

## Checks that changed

| Check | Before | After |
|---|---|---|
| robots.txt exists | 0/5 | 5/5 |
| robots.txt points to the sitemap | 0/2 | 2/2 |
| sitemap.xml exists and lists pages | 0/5 | 5/5 |
| Every page in the sitemap loads | 0/5 | 5/5 |
| Home page title names the person and what they do | 0/4 | 4/4 |
| Home page has a meta description | 0/4 | 4/4 |
| Home page declares a canonical URL | 0/3 | 3/3 |
| Page language is declared | 0/2 | 2/2 |
| Structured data describes a Person with a name | 0/6 | 6/6 |
| Structured data states a job title | 0/3 | 3/3 |
| Structured data links to other profiles | 0/3 | 3/3 |
| Home page text is present without JavaScript | 0/10 | 10/10 |
| Home page has a main heading | 0/3 | 3/3 |
| The name in structured data also appears on the page | 0/4 | 4/4 |
| The job title in structured data also appears on the page | 0/4 | 4/4 |
| A contact method is readable | 0/6 | 6/6 |
| Links to public profiles | 0/4 | 4/4 |
| Profiles in structured data are also visible links | 0/3 | 3/3 |
| A CV or about page is linked from the home page | 0/4 | 4/4 |
| At least one page describes a piece of work in detail | 0/4 | 4/4 |
| The text contains concrete figures (heuristic) | 0/4 | 4/4 |

This score measures whether an agent can reach, read and verify the site. It does not measure or promise search ranking or recommendations.

## Mirror read (illustrative)

The mirror read needs an AI reader, so this part is written by hand to show the format.

| Role the reader named | Before | After | Target? |
|---|---|---|---|
| Senior product designer, health | not found (the reader saw an empty page) | strong | yes |
| UX researcher | not found | medium | not mentioned, the owner chose to keep it |
| Brand designer | not found | not named | not wanted |

Before, the reader could report only the page title, "Home". After, it quoted the intake case study as its main evidence and noted that the page separates Rowan's own work from the team's.

## What changed

| File | Change | Reason |
|---|---|---|
| `index.html` | Text moved from JavaScript into the HTML | Readable without running scripts |
| `index.html` | Title, description, canonical, language, Person structured data | States who the page is about |
| `index.html` | Email as a normal link, links to profiles, the CV and the case study, image alt text | Contact and cross-checking |
| `work/intake-redesign/` | New case study page | Evidence an agent can quote |
| `cv/` | New HTML CV | Dates and titles in readable form |
| `robots.txt`, `sitemap.xml` | New | Crawler policy and page list |

Not changed: layout, typography, colours and the wording of the introduction.
