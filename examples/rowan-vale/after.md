# discover-me audit: examples/rowan-vale/after

**Score: 100 / 100**

| Area | Score |
|---|---|
| Access: can agents reach the site | 25 / 25 |
| Identity: who this is, in machine-readable form | 25 / 25 |
| Readable: is the content there without JavaScript | 25 / 25 |
| Proof and contact: can claims be checked and the person reached | 25 / 25 |

## Access: can agents reach the site

| Check | Result | Points | Detail |
|---|---|---|---|
| robots.txt exists | pass | 5/5 | Found. |
| Search and answer bots are not blocked | pass | 8/8 | None of the checked bots is blocked. |
| robots.txt points to the sitemap | pass | 2/2 | https://rowanvale.example/sitemap.xml |
| sitemap.xml exists and lists pages | pass | 5/5 | 3 URLs listed. |
| Every page in the sitemap loads | pass | 5/5 | All listed pages load. |

## Identity: who this is, in machine-readable form

| Check | Result | Points | Detail |
|---|---|---|---|
| Home page title names the person and what they do | pass | 4/4 | “Rowan Vale · Senior Product Designer at Northwind Health” (56 characters). |
| Home page has a meta description | pass | 4/4 | 128 characters. |
| Home page declares a canonical URL | pass | 3/3 | https://rowanvale.example/ |
| Page language is declared | pass | 2/2 | en |
| Structured data describes a Person with a name | pass | 6/6 | Person: Rowan Vale |
| Structured data states a job title | pass | 3/3 | Senior Product Designer |
| Structured data links to other profiles | pass | 3/3 | https://www.linkedin.com/in/example-rowan-vale, https://github.com/example-rowan-vale |

## Readable: is the content there without JavaScript

| Check | Result | Points | Detail |
|---|---|---|---|
| Home page text is present without JavaScript | pass | 10/10 | 178 words in the raw HTML. |
| Home page has a main heading | pass | 3/3 | 1 h1 element(s). |
| Images carry alt text | pass | 4/4 | 2 of 2 images have alt text. |
| The name in structured data also appears on the page | pass | 4/4 | Visible. |
| The job title in structured data also appears on the page | pass | 4/4 | 3 of 3 title words are visible. |

## Proof and contact: can claims be checked and the person reached

| Check | Result | Points | Detail |
|---|---|---|---|
| A contact method is readable | pass | 6/6 | An email address is readable. |
| Links to public profiles | pass | 4/4 | github.com, linkedin.com |
| Profiles in structured data are also visible links | pass | 3/3 | All sameAs URLs are linked on the site. |
| A CV or about page is linked from the home page | pass | 4/4 | /cv/ |
| At least one page describes a piece of work in detail | pass | 4/4 | 1 page(s) with 150+ words, for example /work/intake-redesign/. |
| The text contains concrete figures (heuristic) | pass | 4/4 | 13 figures found, years excluded. |

## Notes

- Training crawlers blocked by robots.txt: GPTBot, ClaudeBot, Google-Extended, CCBot. Blocking or allowing them is your choice and does not change the score.

Pages read: 3.

This score measures whether an agent can reach, read and verify the site. It does not measure or promise search ranking or recommendations.
