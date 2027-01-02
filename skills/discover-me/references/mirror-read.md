# Mirror read

The mirror read shows the owner how an agent that knows nothing about their goals reads the site. Its value depends on independence, so:

- Start a reader with a clean context (a subagent or a new session).
- Give it only the text files written by `audit.py text`.
- Replace `<ASKER>` with the audience from intake answer 1, for example "a founder who is hiring" or "a company looking for a consultant". With several audiences, run one read for each.
- Tell it nothing else: not what the owner wants to be found for, the owner's other wishes or your own impressions.
- Leave the rest of the prompt unchanged.

## Prompt

```text
You are acting as an agent for <ASKER>. They asked you to evaluate a person
using ONLY that person's website. The pages were exported as plain text
(title, meta description, JSON-LD, body text, links) in the folder: <FOLDER>.
Read every file completely. Do not use the web. Do not assume anything that is not
stated in these files.

Answer from the evidence only:

1. identity: who this person is, current employer and role, location, as stated.
2. fits: the 5 things <ASKER> could most plausibly come to this person for, ranked
   (job roles, kinds of project, services, topics to speak on). For each: the phrase
   as it would be searched, fit (strong / medium / weak), the one or two strongest
   pieces of evidence as short verbatim quotes with the file name, and what
   evidence is missing.
3. self_positioning: the roles, titles and offers the site itself claims, and for
   each whether the body text backs it (backed / partly backed / claimed only).
4. unverifiable: important things this agent would want but cannot verify
   from the site (no external link, no dates, vague numbers).
5. inconsistencies: contradictions or confusing points across pages
   (names, titles, dates, numbers).
6. other_directions: 2 or 3 directions the person could plausibly be pitched for
   that the site does not emphasise, with the evidence that suggests each.
7. contact: how to reach the person, as found.

Be concrete and critical. Do not flatter. Keep every field short.
```

## Using the result

- Check each reported inconsistency against the source before showing it to the owner. Readers misread.
- The inconsistencies and unverifiable items describe the owner personally. Share them with the owner only, and do not publish them.
- Run the mirror read again after editing, with a new reader, and compare the fit list and the two problem lists.
