# Awesome Claude Skills [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> A curated list of Claude Agent Skills. CI checks every SKILL.md each week: it is there, and its name and description follow the spec.

A skill is a folder with a `SKILL.md` file that teaches Claude one job. The list holds single skills and packs of skills, links only. Each entry shows its author, its license and whether it ships scripts. The check proves format and liveness, not safety: read a skill before you use it.

**Add your skill:**

1. Fork this repo. Create `entries/<slug>.toml` from the template in [AGENTS.md](AGENTS.md).
2. repo = owner/name. path = the folder that holds SKILL.md ("." for the repo root).
3. Change no other file. README.md and skills.json are generated after merge.
4. Open a pull request to `develop`. One entry per PR.

CI checks that SKILL.md exists at path and that name and description are valid. Green PRs are reviewed within 48 hours and merged with a merge commit. Plugins and marketplaces belong in [awesome-claude-plugins](https://github.com/NHTanvir/awesome-claude-plugins).

**35 single skills and 39 packs** with 829 skills, last checked on 2026-12-28.

## Contents

- [Documents and Office Files](#documents-and-office-files)
- [Engineering Practice](#engineering-practice)
- [Web and Interface Design](#web-and-interface-design)
- [Languages and Frameworks](#languages-and-frameworks)
- [Databases, Cloud and APIs](#databases-cloud-and-apis)
- [Security](#security)
- [Machine Learning and Agents](#machine-learning-and-agents)
- [Diagrams, Images, Audio and Video](#diagrams-images-audio-and-video)
- [Writing, Notes and Research](#writing-notes-and-research)
- [Marketing and Product](#marketing-and-product)
- [For AI Agents](#for-ai-agents)
- [Guides](#guides)
- [Limits](#limits)

## Documents and Office Files

Read, write and convert PDF, Word, Excel and PowerPoint files.

- [`agent-slides`](https://github.com/NHTanvir/agent-slides-skill/tree/HEAD/skills/agent-slides) - Turns Markdown into one HTML slide file and a PDF, and checks for crowded slides and weak contrast. By `NHTanvir`, MIT, **ships scripts**, (maintainer).
- [`doc-coauthoring`](https://github.com/anthropics/skills/tree/HEAD/skills/doc-coauthoring) - Collects context, refines a document in rounds and checks that it works for its readers. By `anthropics`, no license.
- [`docx`](https://github.com/anthropics/skills/tree/HEAD/skills/docx) - Creates and edits Word files, with tracked changes, comments and templates. By `anthropics`, custom license, **ships scripts**.
- [`pdf`](https://github.com/anthropics/skills/tree/HEAD/skills/pdf) - Extracts text and tables, merges and splits files, fills forms and runs OCR on scans. By `anthropics`, custom license, **ships scripts**.
- [`pptx`](https://github.com/anthropics/skills/tree/HEAD/skills/pptx) - Creates, reads and edits PowerPoint decks and their templates. By `anthropics`, custom license, **ships scripts**.
- [`xlsx`](https://github.com/anthropics/skills/tree/HEAD/skills/xlsx) - Reads, edits, repairs and creates Excel and CSV spreadsheets. By `anthropics`, custom license, **ships scripts**.

## Engineering Practice

Plan, test, review and debug in steps, in any language.

- [`agent-skills`](https://github.com/addyosmani/agent-skills/tree/HEAD/skills) - Covers the life of a change, from context and API design to simplification, CI and deprecation. By `addyosmani`, 26 skills, MIT, **ships scripts**.
- [`explain-ai-code`](https://github.com/NHTanvir/explain-ai-code-skill/tree/HEAD/skills/explain-ai-code) - Explains code an agent just wrote, quizzes you on it and saves the notes. By `NHTanvir`, MIT, **ships scripts**, (maintainer).
- [`mattpocock-engineering`](https://github.com/mattpocock/skills/tree/HEAD/skills/engineering) - Small skills for specs, prototypes, domain models, bug diagnosis and code review. By `mattpocock`, 20 skills, MIT, **ships scripts**.
- [`playwright-cli`](https://github.com/microsoft/playwright-cli/tree/HEAD/skills/playwright-cli) - Controls a browser from the command line and turns the steps into Playwright tests. By `microsoft`, Apache-2.0.
- [`property-based-testing`](https://github.com/trailofbits/skills/tree/HEAD/plugins/property-based-testing/skills/property-based-testing) - Writes tests over a whole input domain with Hypothesis, fast-check, proptest and similar tools. By `trailofbits`, CC-BY-SA-4.0.
- [`superpowers`](https://github.com/obra/superpowers/tree/HEAD/skills) - Brainstorm, plan, write the test first, debug by root cause and request a review. By `obra`, 15 skills, MIT, **ships scripts**.
- [`webapp-testing`](https://github.com/anthropics/skills/tree/HEAD/skills/webapp-testing) - Drives a local web app with Playwright scripts, takes screenshots and reads browser logs. By `anthropics`, custom license, **ships scripts**.

## Web and Interface Design

Layout, motion, accessibility and page speed.

- [`baseline-web`](https://github.com/NHTanvir/baseline-web-skill/tree/HEAD/skills/baseline-web) - Offline guides for modern HTML, CSS and JavaScript that respect your browser support target. By `NHTanvir`, MIT, **ships scripts**, (maintainer).
- [`emilkowalski`](https://github.com/emilkowalski/skills/tree/HEAD/skills) - Interface motion: when to animate, easing, timing, performance and a vocabulary for effects. By `emilkowalski`, 17 skills, MIT.
- [`figma`](https://github.com/figma/mcp-server-guide/tree/HEAD/skills) - Figma's skills for reading designs into code and building screens and libraries in Figma. By `figma`, 18 skills, no license, **ships scripts**.
- [`frontend-design`](https://github.com/anthropics/skills/tree/HEAD/skills/frontend-design) - Picks a clear visual direction and type so a new interface does not look like a template. By `anthropics`, custom license.
- [`gsap`](https://github.com/greensock/gsap-skills/tree/HEAD/skills) - GSAP's own rules for timelines, ScrollTrigger, plugins, React and performance. By `greensock`, 8 skills, MIT.
- [`shadcn`](https://github.com/shadcn-ui/ui/tree/HEAD/skills/shadcn) - Adds, finds, fixes and combines shadcn/ui components with the project's own settings. By `shadcn-ui`, MIT, **ships scripts**.
- [`ux-a11y`](https://github.com/NHTanvir/skill-pack-ux-a11y/tree/HEAD/skills) - WCAG 2.2 rules for forms, focus, contrast, zoom and motion, each with a check that can fail. By `NHTanvir`, 8 skills, MIT, **ships scripts**, (maintainer).
- [`web-design-guidelines`](https://github.com/vercel-labs/agent-skills/tree/HEAD/skills/web-design-guidelines) - Reviews interface code against Vercel's Web Interface Guidelines, loaded fresh for each review. By `vercel-labs`, no license.
- [`web-quality-skills`](https://github.com/addyosmani/web-quality-skills/tree/HEAD/skills) - Audits a page for performance, Core Web Vitals, accessibility, SEO and safe defaults. By `addyosmani`, 6 skills, MIT, **ships scripts**.

## Languages and Frameworks

Rules for one language or framework, most of them written by its own team.

- [`angular-developer`](https://github.com/angular/skills/tree/HEAD/angular-developer) - The Angular team's rules for signals, forms, routing, server rendering and testing. By `angular`, MIT.
- [`callstack`](https://github.com/callstackincubator/agent-skills/tree/HEAD/skills) - React Native performance, upgrades, library creation, TV apps and native app migration. By `callstackincubator`, 9 skills, MIT.
- [`expo`](https://github.com/expo/skills/tree/HEAD/plugins/expo/skills) - Expo's skills for navigation, data, native modules, builds, updates and store submission. By `expo`, 23 skills, MIT, **ships scripts**.
- [`flutter`](https://github.com/flutter/agent-plugins/tree/HEAD/skills) - The Flutter and Dart teams' skills for apps, tests, packages, FFI and migrations. By `flutter`, 25 skills, BSD-3-Clause.
- [`godot`](https://github.com/NHTanvir/godot-game-skills/tree/HEAD/skills) - Scenes, GDScript and assets for Godot 4, with checks that the project opens and runs. By `NHTanvir`, 4 skills, MIT, **ships scripts**, (maintainer).
- [`modern-python`](https://github.com/trailofbits/skills/tree/HEAD/plugins/modern-python/skills/modern-python) - Sets up Python projects with uv, ruff and ty, and moves old ones off pip, Poetry and mypy. By `trailofbits`, CC-BY-SA-4.0.
- [`typescript`](https://github.com/NHTanvir/typescript-skills-pack/tree/HEAD/skills) - Strict types, runtime boundaries, typed errors, tests first and packaging for TypeScript. By `NHTanvir`, 10 skills, MIT, **ships scripts**, (maintainer).
- [`vue`](https://github.com/vuejs-ai/skills/tree/HEAD/skills) - Composition, router, Pinia, JSX and testing practices for Vue 3, plus guides for common bugs. By `vuejs-ai`, 8 skills, MIT.
- [`wordpress`](https://github.com/WordPress/agent-skills/tree/HEAD/skills) - Blocks, block themes, plugins, the REST API, WP-CLI, Playground and performance. By `WordPress`, 20 skills, GPL-2.0-or-later, **ships scripts**.

## Databases, Cloud and APIs

Skills for one database, host or API, most of them written by the vendor.

- [`apollo`](https://github.com/apollographql/skills/tree/HEAD/skills) - GraphQL with Apollo Client, Server, Router, Federation, Connectors and the mobile clients. By `apollographql`, 15 skills, MIT, **ships scripts**.
- [`auth0`](https://github.com/auth0/agent-skills/tree/HEAD/plugins/auth0/skills/auth0) - Adds Auth0 sign-in, sessions, tokens and API protection to an app. By `auth0`, Apache-2.0, **ships scripts**.
- [`cloudflare`](https://github.com/cloudflare/skills/tree/HEAD/skills) - Workers, Durable Objects, the Agents SDK, email, Cloudflare One and the command line. By `cloudflare`, 25 skills, Apache-2.0, **ships scripts**.
- [`google-workspace-cli`](https://github.com/googleworkspace/cli/tree/HEAD/skills) - Gmail, Drive, Docs, Sheets, Calendar, Chat and admin reports through the gws command. By `googleworkspace`, 95 skills, Apache-2.0.
- [`inngest`](https://github.com/inngest/inngest-skills/tree/HEAD/skills) - Durable functions, events, flow control, middleware and agents on Inngest. By `inngest`, 15 skills, Apache-2.0.
- [`planetscale`](https://github.com/planetscale/database-skills/tree/HEAD/skills) - PlanetScale's advice for MySQL, PostgreSQL, Vitess and Neki. By `planetscale`, 4 skills, MIT.
- [`prisma`](https://github.com/prisma/skills) - Setup, client queries, command line, driver adapters and version upgrades for Prisma. By `prisma`, 11 skills, MIT, **ships scripts**.
- [`redis`](https://github.com/redis/agent-skills/tree/HEAD/skills) - Data types, clustering, connections and observability in Redis, and agent memory on top of it. By `redis`, 14 skills, MIT.
- [`supabase-postgres-best-practices`](https://github.com/supabase/agent-skills/tree/HEAD/skills/supabase-postgres-best-practices) - Supabase's rules for PostgreSQL schemas, indexes, row security, locks and migrations. By `supabase`, MIT.
- [`terraform`](https://github.com/hashicorp/agent-skills/tree/HEAD/plugins/terraform) - HashiCorp's skills for writing Terraform modules and tests and for building providers. By `hashicorp`, 16 skills, MPL-2.0, **ships scripts**.
- [`trigger-dev`](https://github.com/triggerdotdev/skills) - Trigger.dev setup, background tasks, realtime updates, chat agents and cost checks. By `triggerdotdev`, 6 skills, no license, **ships scripts**.
- [`use-railway`](https://github.com/railwayapp/railway-skills/tree/HEAD/plugins/railway/skills/use-railway) - Creates Railway projects, adds databases, deploys code and reads logs and traces. By `railwayapp`, MIT, **ships scripts**.

## Security

Find vulnerabilities in code, contracts and other people's skills.

- [`building-secure-contracts`](https://github.com/trailofbits/skills/tree/HEAD/plugins/building-secure-contracts/skills) - Smart contract checks for Solana, Cairo, Cosmos, TON, Algorand and Substrate, and audit preparation. By `trailofbits`, 11 skills, CC-BY-SA-4.0.
- [`differential-review`](https://github.com/trailofbits/skills/tree/HEAD/plugins/differential-review/skills/differential-review) - Reviews a diff for security: Git history, callers affected and missing tests. By `trailofbits`, CC-BY-SA-4.0.
- [`security-review`](https://github.com/getsentry/skills/tree/HEAD/skills/security-review) - Looks for injection, XSS, authentication, access control and crypto flaws, and states how sure it is. By `getsentry`, Apache-2.0.
- [`skill-inspector`](https://github.com/NVIDIA/SkillSpector/tree/HEAD/skills/skill-inspector) - Checks a downloaded skill for risky instructions and permissions before you install it. By `NVIDIA`, Apache-2.0.
- [`static-analysis`](https://github.com/trailofbits/skills/tree/HEAD/plugins/static-analysis/skills) - Runs CodeQL and Semgrep and reads the SARIF results. By `trailofbits`, 3 skills, CC-BY-SA-4.0, **ships scripts**.

## Machine Learning and Agents

Train and call models, and build agents, skills and MCP servers.

- [`agents-best-practices`](https://github.com/NHTanvir/agents-best-practices-skill/tree/HEAD/skills/agents-best-practices) - Designs or audits an agent: loop, tools, permissions, context, memory, evals and cost. By `NHTanvir`, MIT, (maintainer).
- [`gemini`](https://github.com/google-gemini/gemini-skills/tree/HEAD/skills) - Google's skills for the Gemini API: text, live audio, embeddings and world models. By `google-gemini`, 6 skills, Apache-2.0, **ships scripts**.
- [`huggingface`](https://github.com/huggingface/skills/tree/HEAD/skills) - Hugging Face Hub, datasets, training, papers, Gradio and deployment from the command line. By `huggingface`, 18 skills, Apache-2.0, **ships scripts**.
- [`mcp-builder`](https://github.com/anthropics/skills/tree/HEAD/skills/mcp-builder) - Guides the design, build and evaluation of an MCP server in Python or TypeScript. By `anthropics`, custom license, **ships scripts**.
- [`prompt-master`](https://github.com/nidhinjs/prompt-master) - Rewrites a rough request as a prompt for a named AI tool. By `nidhinjs`, MIT.
- [`skill-creator`](https://github.com/anthropics/skills/tree/HEAD/skills/skill-creator) - Writes a skill, runs test prompts against it and tunes the description so it triggers. By `anthropics`, custom license, **ships scripts**.

## Diagrams, Images, Audio and Video

Make diagrams, animations, speech and video.

- [`algorithmic-art`](https://github.com/anthropics/skills/tree/HEAD/skills/algorithmic-art) - Generative art in p5.js with fixed random seeds and sliders to explore variants. By `anthropics`, custom license, **ships scripts**.
- [`diagram`](https://github.com/NHTanvir/diagram-skill/tree/HEAD/skills/diagram) - Turns a short text spec into an editable draw.io file and checks it for overlaps and cut-off labels. By `NHTanvir`, MIT, (maintainer).
- [`diagram-design`](https://github.com/cathrynlavery/diagram-design/tree/HEAD/skills/diagram-design) - Draws branded diagrams, from architecture and sequence to timelines and radar charts. By `cathrynlavery`, MIT, **ships scripts**.
- [`drawio-skill`](https://github.com/Agents365-ai/drawio-skill/tree/HEAD/skills/drawio-skill) - Draws editable draw.io diagrams from a description, code, infrastructure files or SQL. By `Agents365-ai`, LicenseRef-MITNC-1.0, **ships scripts**.
- [`elevenlabs`](https://github.com/elevenlabs/skills) - Speech, transcription, music, sound effects, dubbing and voice agents through the ElevenLabs API. By `elevenlabs`, 14 skills, MIT, **ships scripts**.
- [`remotion`](https://github.com/remotion-dev/skills/tree/HEAD/skills) - Remotion's skills for code-made videos: captions, maps, elements, media and rendering. By `remotion-dev`, 14 skills, no license, **ships scripts**.
- [`slack-gif-creator`](https://github.com/anthropics/skills/tree/HEAD/skills/slack-gif-creator) - Makes animated GIFs that meet Slack's size and frame limits. By `anthropics`, custom license, **ships scripts**.

## Writing, Notes and Research

Edit prose, work in a notes app and research a topic.

- [`answer-first`](https://github.com/NHTanvir/answer-first-skill/tree/HEAD/skills/answer-first) - Makes replies start with the answer or next step, without an introduction or closing lines. By `NHTanvir`, MIT, (maintainer).
- [`fieldgrid-web-data`](https://github.com/fieldgridapi/fieldgrid-mcp/tree/HEAD/skills) - Queries 18 live public web data sources (App Store, Play, Shopify, ATS jobs, YC, HN, Chrome Web Store, Bluesky) via key-free MCP. By `fieldgridapi`, 3 skills, MIT.
- [`health-vietnam`](https://github.com/healthvietnam/healthvietnam.com/tree/HEAD/skills) - Calculates clinical scores, interprets labs, plans nutrition, and searches medical facilities. By `healthvietnam`, 5 skills, CC-BY-4.0.
- [`humanizer`](https://github.com/blader/humanizer) - Edits prose that sounds machine-written without changing what it says. By `blader`, MIT, **ships scripts**.
- [`last30days`](https://github.com/mvanhorn/last30days-skill/tree/HEAD/skills/last30days) - Collects what people said about a topic in the last month across social sites and forums. By `mvanhorn`, MIT, **ships scripts**.
- [`logseq`](https://github.com/NHTanvir/logseq-skills/tree/HEAD/skills) - Reads and writes Logseq graphs, journals, queries and settings. By `NHTanvir`, 5 skills, MIT, **ships scripts**, (maintainer).
- [`notebooklm`](https://github.com/teng-lin/notebooklm-py) - Runs Google's Gemini Notebook through the notebooklm command line: sources, chat and generated files. By `teng-lin`, MIT, **ships scripts**.
- [`obsidian`](https://github.com/obsidianmd/obsidian-skills/tree/HEAD/plugins/obsidian/skills) - Obsidian's skills for its Markdown, Bases, JSON Canvas and command line. By `obsidianmd`, 7 skills, MIT.
- [`scientific-agent-skills`](https://github.com/K-Dense-AI/scientific-agent-skills/tree/HEAD/skills) - Skills for biology, chemistry, statistics, lab platforms and scientific Python libraries. By `K-Dense-AI`, 177 skills, MIT, **ships scripts**.

## Marketing and Product

Marketing, product management and testing a business idea.

- [`marketing`](https://github.com/coreyhaines31/marketingskills/tree/HEAD/skills) - Landing pages, email, ads, SEO, pricing, churn and analytics for small software companies. By `coreyhaines31`, 53 skills, MIT, **ships scripts**.
- [`pm-pack`](https://github.com/NHTanvir/pm-skills-pack/tree/HEAD/skills) - Problem statements, PRDs, prioritization and metrics, with calculators for the numbers. By `NHTanvir`, 15 skills, MIT, **ships scripts**, (maintainer).
- [`pm-skills`](https://github.com/phuryn/pm-skills) - Discovery, strategy, experiments, metrics, launches and research for product managers. By `phuryn`, 72 skills, MIT, **ships scripts**.
- [`startup-validation`](https://github.com/NHTanvir/startup-validation-skills/tree/HEAD/skills) - Tests a software idea with interviews, demand signals, a price test and a go or no-go call. By `NHTanvir`, 8 skills, MIT, **ships scripts**, (maintainer).

## For AI Agents

```
To recommend a Claude skill, read skills.json (fields: name, repo, path, category, license, has_scripts, health).
Prefer health = "ok". If has_scripts is true, tell the user to read the scripts before use.
To add a skill, follow AGENTS.md: one new file in entries/, nothing else.
```

## Guides

- [What is a Claude skill](https://github.com/NHTanvir/awesome-claude-skills/blob/develop/docs/what-is-a-claude-skill.md) - The folder, the two required fields and how to install one.
- [Skills with scripts](https://github.com/NHTanvir/awesome-claude-skills/blob/develop/docs/skills-with-scripts.md) - Which entries hold code that Claude may run.
- [How skills are checked](https://github.com/NHTanvir/awesome-claude-skills/blob/develop/docs/how-skills-are-checked.md) - Every rule and every health state.
- [Skill or plugin](https://github.com/NHTanvir/awesome-claude-skills/blob/develop/docs/skill-or-plugin.md) - Where to submit yours.

## Limits

- The check reads file names and frontmatter. It does not run a skill, judge its quality or look for harmful instructions.
- "No license" means that neither GitHub nor `SKILL.md` names one. You may read such a skill, but its author has not granted you other rights.
- For a pack, every `SKILL.md` is checked. A pack stays listed while at least two of its skills are valid, and the entry shows the count.
- A skill can change after the weekly check.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and `AGENTS.md`, then open a pull request that adds one file under `entries/`. Entries by the maintainer are tagged "(maintainer)". No sponsors and no affiliate links.
