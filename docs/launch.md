# V2 launch kit

## Product Hunt listing draft

**Name** · Claude Code Field Guide

**Tagline** · Install Claude Code skills by the job you need to do

**Description** · Pick a workflow, copy its project-local install commands and try the starter prompt. The guide pairs 25 skills into 11 kits, from reviewing a Postgres migration to captioning a product demo. Each kit links its upstream sources and gives you a way to check the result.

**Destination after release** · [Workflow guide](https://ravaniroshan.github.io/claude-code-ecosystem-guide/)

**Gallery** · [Catalog and featured workflow](assets/v2-catalog.png) · [Inside the React review kit](assets/v2-workflow.png)

### Maker’s first comment

I built the first edition to answer a question I kept running into while using Claude Code. Which of these projects could help with the work in front of me?

The directory grew to 118 repositories. I could find a promising project and still spend the next half hour figuring out which skill to install and what to try first.

For V2 I started from the task. Take the React review kit. It gives you three skills, the commands to install those specific versions, and a prompt that asks for a finding you can reproduce in a browser. If you have a Figma frame you can connect it. A working local app is enough to try the review.

I’d like feedback from one real task. Which kit did you try, and where did you have to figure something out yourself?

### GitHub release notes

V2 adds a searchable skill catalog and 11 task-based workflow kits. Each kit includes a project-local installation block, upstream source links, a starter prompt and a result check. Six optional MCP integrations explain the setup and access they need. The original directory and creative recipes remain available. [Browse the kits](https://ravaniroshan.github.io/claude-code-ecosystem-guide/#workflows)

## Demonstration

| Time | Show |
| --- | --- |
| 0 to 8 s | Open the catalog. Type “migration” in the workflow search and open the matching kit. |
| 8 to 20 s | Show the source pins, copy the install block and run it in an empty demo project. A cut can skip the package download. |
| 20 to 35 s | Open Claude Code and display the two skills. Paste the starter prompt alongside a short example migration. |
| 35 to 50 s | Show the review against the kit’s staging check. Use an actual result from the recording. End on the workflow URL. |

## Launch sequence

1. **Before announcing**, merge the V2 PR, verify the published Pages URL on a phone and open a kit from a fresh checkout. Check the gallery images and a copy button on the production origin.
2. **At release**, tag the reviewed commit with the intended V2 release tag and use the release notes above. Publish the Product Hunt listing when the demo and production URL are ready. [Product Hunt launch guide](https://www.producthunt.com/launch)
3. **On the first day**, ask early users which kit they attempted, whether the installation completed and which result check they could reproduce. Use the existing submission form for a broken pin or unclear prerequisite.
4. **After one week**, count distinct people who reported a completed task, setup failures by workflow, and requests with a concrete input. Record the denominator as people who supplied feedback. GitHub stars and page visits do not establish completed installs.

Use this initial target for the launch. Three independent users can complete the same kit from a clean project and describe the result. The site has no installation telemetry.
