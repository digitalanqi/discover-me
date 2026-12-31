# discover-me audit: examples/rowan-vale/before

**Score: 12 / 100**

| Area | Score |
|---|---|
| Access: can agents reach the site | 8 / 25 |
| Identity: who this is, in machine-readable form | 0 / 25 |
| Readable: is the content there without JavaScript | 4 / 25 |
| Proof and contact: can claims be checked and the person reached | 0 / 25 |

## Access: can agents reach the site

| Check | Result | Points | Detail |
|---|---|---|---|
| robots.txt exists | FAIL | 0/5 | No robots.txt was returned. |
| Search and answer bots are not blocked | pass | 8/8 | None of the checked bots is blocked. |
| robots.txt points to the sitemap | FAIL | 0/2 | No Sitemap line. |
| sitemap.xml exists and lists pages | FAIL | 0/5 | No sitemap was returned. |
| Every page in the sitemap loads | FAIL | 0/5 | No sitemap pages to test. |

## Identity: who this is, in machine-readable form

| Check | Result | Points | Detail |
|---|---|---|---|
| Home page title names the person and what they do | FAIL | 0/4 | “Home” (4 characters). |
| Home page has a meta description | FAIL | 0/4 | No meta description. |
| Home page declares a canonical URL | FAIL | 0/3 | No canonical link. |
| Page language is declared | FAIL | 0/2 | No lang attribute on <html>. |
| Structured data describes a Person with a name | FAIL | 0/6 | No schema.org Person with a name in JSON-LD. |
| Structured data states a job title | FAIL | 0/3 | No jobTitle. |
| Structured data links to other profiles | FAIL | 0/3 | No sameAs. |

## Readable: is the content there without JavaScript

| Check | Result | Points | Detail |
|---|---|---|---|
| Home page text is present without JavaScript | FAIL | 0/10 | 0 words in the raw HTML. |
| Home page has a main heading | FAIL | 0/3 | 0 h1 element(s). |
| Images carry alt text | pass | 4/4 | No <img> elements on the home page. |
| The name in structured data also appears on the page | FAIL | 0/4 | No structured name to compare. |
| The job title in structured data also appears on the page | FAIL | 0/4 | No structured job title to compare. |

## Proof and contact: can claims be checked and the person reached

| Check | Result | Points | Detail |
|---|---|---|---|
| A contact method is readable | FAIL | 0/6 | No readable way to contact the person on the home page. |
| Links to public profiles | FAIL | 0/4 | No links to LinkedIn, GitHub or similar profiles. |
| Profiles in structured data are also visible links | FAIL | 0/3 | No sameAs to compare. |
| A CV or about page is linked from the home page | FAIL | 0/4 | No link to a CV, resume or about page. |
| At least one page describes a piece of work in detail | FAIL | 0/4 | No inner page with 150 or more words about a project. |
| The text contains concrete figures (heuristic) | FAIL | 0/4 | 0 figures found, years excluded. |

## What to fix, largest gain first

- **Home page text is present without JavaScript** (+10): Put the main text in the HTML itself. Many agents do not run JavaScript, so text added by scripts is invisible to them.
- **Structured data describes a Person with a name** (+6): Add a JSON-LD block of type Person with name, jobTitle, url and sameAs.
- **A contact method is readable** (+6): Show an email address as plain text or a mailto link. If your host obfuscates emails, turn that off or add another channel.
- **robots.txt exists** (+5): Add a robots.txt that states which crawlers may read the site and where the sitemap is.
- **sitemap.xml exists and lists pages** (+5): Publish a sitemap.xml that lists every page you want found.
- **Every page in the sitemap loads** (+5): Remove dead URLs from the sitemap or restore the pages.
- **Home page title names the person and what they do** (+4): Use a title of 10 to 70 characters with your name and role, for example “Name · Role at Company”.
- **Home page has a meta description** (+4): Write one or two sentences (50 to 200 characters) saying who you are, what you do and for whom.
- **The name in structured data also appears on the page** (+4): Use the same name in the visible text and in the structured data. Agents distrust data they cannot see on the page.
- **The job title in structured data also appears on the page** (+4): State the same role in the visible text.
- **Links to public profiles** (+4): Link at least one public profile that confirms the same name and role.
- **A CV or about page is linked from the home page** (+4): Link a CV or about page from the home page, as HTML and not only as a PDF or image.
- **At least one page describes a piece of work in detail** (+4): Write up one project as its own page: the problem, what you did yourself, and the result.
- **The text contains concrete figures (heuristic)** (+4): Where you have real numbers, state them: team size, users, time saved, results. Do not invent any.
- **Home page declares a canonical URL** (+3): Add <link rel="canonical" href="https://your-domain/"> so www and non-www copies count as one page.
- **Structured data states a job title** (+3): Add jobTitle to the Person, using the title you actually hold.
- **Structured data links to other profiles** (+3): List your LinkedIn, GitHub or other public profiles in sameAs so agents can cross-check you.
- **Home page has a main heading** (+3): Add an <h1> that states the main point of the page.
- **Profiles in structured data are also visible links** (+3): Add visible links for every sameAs URL, for example in the footer.
- **robots.txt points to the sitemap** (+2): Add a line such as: Sitemap: https://your-domain/sitemap.xml
- **Page language is declared** (+2): Add lang to the <html> tag, for example <html lang="en">.

Pages read: 1.

This score measures whether an agent can reach, read and verify the site. It does not measure or promise search ranking or recommendations.
