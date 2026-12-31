# Checklist

## What the script checks (100 points)

### Access, 25 points

| Check | Points | Why it matters |
|---|---|---|
| robots.txt exists | 5 | States your crawler policy instead of leaving it to defaults. |
| Search and answer bots are not blocked | 8 | Googlebot, Bingbot, OAI-SearchBot, ChatGPT-User, PerplexityBot, Perplexity-User, Claude-SearchBot and Claude-User fetch pages when someone searches or asks about you. |
| robots.txt points to the sitemap | 2 | The cheapest way to tell crawlers which pages exist. |
| sitemap.xml exists and lists pages | 5 | Inner pages such as case studies are often never found otherwise. |
| Every page in the sitemap loads | 5 | Dead entries waste the few requests a crawler spends on a small site. |

Training crawlers (GPTBot, ClaudeBot, Google-Extended, CCBot, Bytespider) are reported but not scored. Blocking them keeps your work out of training data and does not stop answer bots from reading the site when asked. Decide deliberately, then write it down in robots.txt.

### Identity, 25 points

| Check | Points | Why it matters |
|---|---|---|
| Title names the person and role | 4 | The title is the label an agent sees in search results. "Home" says nothing. |
| Meta description | 4 | Often quoted as the summary of the page. |
| Canonical URL | 3 | Merges www, non-www and trailing-slash copies into one page. |
| Language declared | 2 | Helps bilingual sites get matched to the right query language. |
| JSON-LD Person with name | 6 | An unambiguous statement of who the page is about. |
| jobTitle | 3 | Use the title you hold, not the one you want. |
| sameAs | 3 | Lets an agent cross-check you against LinkedIn, GitHub and so on. |

### Readable, 25 points

| Check | Points | Why it matters |
|---|---|---|
| Home page text present without JavaScript | 10 | Many agents fetch raw HTML and never run scripts. Text added by JavaScript does not exist for them. |
| Main heading | 3 | Tells a reader what the page is about. |
| Image alt text | 4 | Work shown only as images or video is invisible without it. |
| Structured name also visible | 4 | Data that cannot be seen on the page is treated as less trustworthy. |
| Structured job title also visible | 4 | Same reason. |

### Proof and contact, 25 points

| Check | Points | Why it matters |
|---|---|---|
| Contact method readable | 6 | An agent that cannot find a way to reach you cannot pass you on. Email obfuscation by the host hides the address from agents too. |
| Links to public profiles | 4 | Independent places that confirm the same person. |
| sameAs URLs are visible links | 3 | Keeps structured data and page content in agreement. |
| CV or about page linked | 4 | A PDF or an image alone is hard to read; offer HTML as well. |
| One page describes a piece of work in detail | 4 | The evidence an agent quotes when it explains why you fit. |
| Concrete figures (heuristic) | 4 | Specific, real numbers are quoted far more often than adjectives. Never invent them. |

## What the script cannot check

Do these by hand and record the result in the report.

**Consistency**

- Dates, titles and employer names agree between the home page, the CV page, the PDF CV and LinkedIn.
- One name is used everywhere, and any other name (legal name, handle) is explained once.
- Every "led", "owned" or "built" states the scope: alone, with a team, or one part of a product.

**Off-site (discovery)**

- The site is linked from LinkedIn, GitHub, X and any other profile, and those profiles link back.
- The site is registered in Google Search Console and Bing Webmaster Tools, and the sitemap is submitted. Bing's index feeds several AI assistants.
- At least one page on someone else's domain mentions the person by the same name: a talk listing, a company blog post, an interview, a repository.

**Host settings**

- Bot protection or a "block AI bots" switch at the CDN is not overriding robots.txt.
- Email address obfuscation is off, or the address is offered in another readable form.
- HTTPS is enforced, and the www and bare domains do not serve two separate copies.

**Evidence over time**

- If the host reports crawler requests (for example Cloudflare's AI crawler view), note the requests per crawler for a 7-day window before the change and again two weeks after. This shows whether crawlers come, not whether anyone is recommended.
