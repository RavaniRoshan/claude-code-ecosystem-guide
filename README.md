# Claude Code Field Guide

Pick a job, install a small set of skills into your project, and give Claude Code a task with a result you can check.

**V2 opens with 11 workflow kits, 25 individually installable skills and 6 optional MCP integrations.** The wider directory still covers 118 repositories across 11 domains. Skills and repositories are different units and can overlap.

[Open the guide](https://ravaniroshan.github.io/claude-code-ecosystem-guide/) · [Browse the catalog](https://ravaniroshan.github.io/claude-code-ecosystem-guide/#catalog) · [Explore the original directory](https://ravaniroshan.github.io/claude-code-ecosystem-guide/directory.html)

![The workflow catalog with the featured React review kit and searchable workflow cards](docs/assets/v2-catalog.png)

## Quick start

Try **Review a React pull request** in a checkout that has a changed React route. From that project folder, with Git and Node.js 22.20+ installed, run:

```sh
npx --yes skills@1.10.0 add vercel-labs/agent-skills@5a37a6329fbad3666c3207392a6a7c0110e92efb --skill vercel-react-best-practices web-design-guidelines --agent claude-code --copy --yes
npx --yes skills@1.10.0 add anthropics/skills@6e83444ffacecd38b93d1be8381967de84a427f6 --skill webapp-testing --agent claude-code --copy --yes
```

These commands copy three skills into the project’s `.claude/skills/` and record their sources in `skills-lock.json`. An existing copy with the same name can be replaced. Start Claude Code in that folder and type `/skills` to see the installed names. For the browser step, start the app and install Python Playwright and its Chromium browser.

> Review the changed route against the base branch. Trace its first data request, check keyboard focus through the changed UI, then reproduce the most important finding locally. Give me the file, observed behavior and a check I can rerun.

Each kit has its own setup block. You can also open a single catalog entry and install that skill alone. Account-backed MCP connections have separate setup steps. [Open the React review kit](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/react-review.html)

## Find a workflow

| What you want to do | What you leave with |
| --- | --- |
| [Review a React pull request](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/react-review.html) | A file-level finding and a repeatable browser check |
| [Build an offline-aware Expo screen](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/expo-screen.html) | A native list with loading, retry and cached states |
| [Review a Postgres migration](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/postgres-migration.html) | A staging rehearsal and rollback check |
| [Build a stateful Worker](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/worker-counter.html) | A locally tested Durable Object with a per-room counter |
| [Turn a dataset into a Gradio demo](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/dataset-demo.html) | A local demo with traceable example rows |
| [Prepare a product launch](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/release-brief.html) | A page draft and first-day channel plan |
| [Turn a workbook into a decision deck](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/decision-deck.html) | Editable slides with figures traced to source cells |
| [Caption a product walkthrough](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/captioned-demo.html) | A captioned MP4 and a release still |
| [Build and evaluate an MCP tool](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/mcp-tool.html) | A fixture-backed read tool and an evaluation |
| [Turn a bug report into a regression test](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/incident-repro.html) | A failing and passing browser test with a handoff |
| [Simplify a component API](https://ravaniroshan.github.io/claude-code-ecosystem-guide/workflows/component-api.html) | Migrated call sites and a keyboard check |

## How curation works

A skill enters the V2 catalog when it has an identifiable upstream author, a specific job in a workflow, a working project install and a result a reader can inspect. Each skill links to the reviewed `SKILL.md` at a full Git commit. Each connection links to its provider’s setup guide and describes the account access it needs. The December 2, 2026 review covers the workflow catalog. The directory displays its own star snapshot date.

The browser guide needs no account. Open `index.html` from a checkout, or run `python -m http.server 8000` and visit `http://localhost:8000`. The static pages and install commands remain readable offline. Installing packages or using a hosted connector needs a network connection.

[Selection and update process](CONTRIBUTING.md) · [Catalog JSON](data/catalog.json) · [V2 plan and release notes](docs/v2.md) · [Launch materials](docs/launch.md)

## Contributing

Suggest a skill with a real use case and an upstream source, or report a kit that failed and the step where it stopped. [Open the submission form](https://github.com/RavaniRoshan/claude-code-ecosystem-guide/issues/new?template=submit-repo.yml)

## Notices

This is an independent community guide. Claude Code is an Anthropic product. The guide links to third-party skills and services, each with its own license, runtime requirements and account terms.
