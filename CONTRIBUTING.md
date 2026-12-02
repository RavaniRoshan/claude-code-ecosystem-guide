# Curating the guide

## Decide where an entry belongs

Use the workflow catalog for a specific installable skill or a documented MCP connection. Use the ecosystem directory for broader frameworks, products and collections. An existing directory repository can supply several distinct skills.

For a workflow entry, identify the publisher and link its primary source. Prefer a tool maintained by the project it documents. A community entry can earn its place with an inspectable implementation and a concrete result. Compare it with the closest existing entry. Include both when a reader can explain when to choose each.

Before adding a kit, write down its input, expected output and one check a reader can do. Assign each skill a distinct step. Connect a service only when it contributes context that the local skills cannot provide. State the required account and give a local alternative when possible.

## Edit the catalog

1. Edit `data/catalog.json`. For a new source, record the repository, full reviewed commit and review date. Inspect the actual `SKILL.md` and use its frontmatter name as the skill ID. The file path and folder name can differ from that name.
2. Add the entry to a workflow. Explain its fit and a limitation such as required tooling, network access, account permissions or a license to inspect. For MCP entries, record the provider’s current documentation URL and HTTPS endpoint. Never put credentials in an example.
3. Render the site and check the generated files. Commit the data and HTML together. If retiring a workflow, remove its generated page and update inbound links. If the README quick start changes, update the example too.
4. Test the selected skill installation in a clean project. Check its `skills-lock.json` for the reviewed commits and skill paths. Run the first task yourself when the requisite account or project is available and report exactly what was exercised.

```sh
python scripts/build.py
python scripts/build.py --check
python -m unittest discover -s tests
python scripts/check-installs.py react-review
```

The first three commands use the Python standard library. The install check needs Git, Node.js 22.20+ and npm registry/GitHub access. It creates temporary projects. Omit the workflow ID to exercise every kit. The public site serves the committed HTML directly.

## Re-review and retirement

Review a pin when an upstream release changes the install path or behavior, a reader reports a failure, or the monthly editorial review comes due. Compare the upstream diff with the previous pin, read any changed scripts or prerequisites, run the affected kit and then advance its review date. Treat a rename, archived source or failing install as grounds to repair or retire an entry. A star update cannot advance a skill’s review date.

The directory uses the existing monthly GitHub Action to propose a separate star snapshot. A failed API read keeps the last complete snapshot. To preview its diff, run `python scripts/refresh-stars.py --dry-run` with GitHub API access. Edit the directory’s HTML when changing historical entries and update the displayed counts if the roster changes.
