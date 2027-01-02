# discover-me

[中文说明](README.zh-CN.md)

A skill for AI coding agents that checks whether **your personal site can be found, read and verified by other people's AI agents**, and helps you fix it without redesigning anything.

It is built for one situation: someone asks their agent "find me the right person for this". That someone may be a recruiter, a founder, a client, a partner or an investor. If your portfolio is the best evidence of what you can do, that agent has to be able to reach it, read it without running JavaScript, confirm who you are, and find a way to contact you.

Most GEO tools are made for companies and marketing teams. This one is for a single person with a portfolio.

## What it does

1. **Asks what you want.** Who should find you (recruiters, founders, clients, partners, investors, press), what should they come to you for (a job, project work, consulting, a talk), and what must stay private or untouched? Three questions, one round.
2. **Mirror read.** A fresh AI reader, who does not know your goals, reads only your site and reports what people would come to you for, what it could not verify, and where your pages contradict each other.
3. **Technical audit.** A script scores the site out of 100 across access, identity, readability, and proof and contact.
4. **Diff.** What you want, line by line against what an agent actually sees. This is also when it asks what you would rather not be matched to, with the reader's list in front of you.
5. **Edits with consent.** Proposals first. Nothing changes until you approve, and your design and voice stay as they are.
6. **Before and after report.** The same checks run again on the edited copy.

## Try the audit without an agent

Python 3.8 or newer, no dependencies.

```bash
git clone https://github.com/digitalanqi/discover-me.git
cd discover-me
python3 skills/discover-me/scripts/audit.py audit https://your-site.com
```

A local folder works too:

```bash
python3 skills/discover-me/scripts/audit.py audit ./my-site --json before.json
# ... edit ...
python3 skills/discover-me/scripts/audit.py audit ./my-site --json after.json
python3 skills/discover-me/scripts/audit.py compare before.json after.json
```

## Install as a skill

discover-me follows the open [Agent Skills](https://agentskills.io) format (a folder with a `SKILL.md`), so it works in any agent that supports that format, including Claude Code, Codex, Cursor, Gemini CLI, Factory Droid and OpenCode.

**Any supported agent, one command.** The [`skills`](https://github.com/vercel-labs/skills) installer detects the agents on your machine and puts the skill in the right place:

```bash
npx skills add digitalanqi/discover-me
```

Add `-g` to install it for every project instead of only the current one.

**By hand.** Copy the folder `skills/discover-me` into your agent's skills folder. Check your agent's documentation for the location.

**No skills support?** Give your agent this repository and say: "Read `skills/discover-me/SKILL.md` and follow it for my site." The skill is plain Markdown plus one Python script.

Then ask: "Use discover-me on my portfolio at https://your-site.com".

## Example

[`examples/rowan-vale`](examples/rowan-vale) is a fictional designer's portfolio, before and after. Both versions look the same in a browser. The score goes from **12 to 100**, because the first version draws all of its text with JavaScript and has no robots.txt, sitemap, structured data or readable contact.

![The example portfolio home page](examples/rowan-vale/screenshot.png)

## What the score means

The score tells you whether an agent can reach, read and verify your site. It does **not** predict ranking, traffic or whether anyone will recommend you. Being found also depends on things outside your site: search indexing, your LinkedIn and GitHub, and mentions on other people's pages. The skill lists those as manual checks.

## What it will not do

- Hide text or instructions for AI agents.
- Show crawlers different content from visitors.
- Invent numbers, titles, awards or endorsements.
- Stuff keywords or generate FAQ pages.

An agent that evaluates a candidate also looks for manipulation. Being flagged costs more than not being found.

## Development

```bash
python3 -m unittest discover -s tests
```

## License

MIT. Made by [Digital Anqi](https://digitalanqi.com) and [qianyuans](https://github.com/qianyuans).
