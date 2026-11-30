<div align="center">

<img src="assets/flow.svg" alt="ADRBook animated mark" width="100%">

# ADRBook

**Keep the reasoning behind architecture decisions beside the code that depends on them.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![Dependencies](https://img.shields.io/badge/dependencies-standard%20library-16A34A)
![License](https://img.shields.io/badge/license-MIT-8B5CF6)

</div>

ADRBook creates numbered Architecture Decision Records (ADRs) as plain Markdown files. The records stay in your repository, so they can be reviewed, diffed and versioned like source code.

## Why it exists

Architecture decisions are easy to lose in chat threads and pull-request comments. ADRBook gives a project a small, searchable decision history without requiring a hosted service or a database.

## Features

- Create sequentially numbered ADR files.
- Track Proposed, Accepted, Rejected, Superseded and Deprecated decisions.
- Search the complete Markdown content.
- Keep records in any directory; docs/adr is the default.
- No network calls, telemetry or third-party packages.

## Quick start

Python 3.10 or newer is required.

\`\`\`bash
python3 main.py new "Use SQLite for local state" \\
  --context "The application needs a portable local store." \\
  --decision "Use Python's sqlite3 module." \\
  --consequences "No external database service is required."
python3 main.py list
python3 main.py search "portable"
python3 main.py status docs/adr/0001-use-sqlite-for-local-state.md Accepted
\`\`\`

## Commands

| Command | Purpose |
|---|---|
| new TITLE | Create the next numbered record |
| list | Show record number, title and status |
| search QUERY | Search titles and record bodies |
| status FILE VALUE | Update a record's lifecycle status |

Use the --directory path/to/records option with new, list and search to choose another folder. Run python3 main.py --help for the complete syntax.

## Verify

\`\`\`bash
python3 main.py --self-test
python3 -m unittest discover -s tests -v
\`\`\`

The checks create temporary ADRs, verify numbering and search, update a status, then remove the temporary directory.

## Design notes

- **Storage:** one UTF-8 Markdown file per decision.
- **Portability:** the files are readable without ADRBook.
- **Safety:** existing records are never overwritten; status changes target only the supplied Markdown file.

## Contributing

Open an issue with a reproducible example, or submit a pull request with a focused change and a passing test suite.

## License

MIT. See [LICENSE](LICENSE).

---

## More from ERROR404DT

Explore more developer tools, experiments, and projects at [error404dt.ir](https://error404dt.ir).
