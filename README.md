# Redirect Rescue
[![CI](https://github.com/drakeg/redirect-rescue/actions/workflows/ci.yml/badge.svg)](https://github.com/drakeg/redirect-rescue/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)](https://www.python.org/) [![Docker](https://img.shields.io/badge/Docker-test%20image-blue?logo=docker)](https://www.docker.com/)
[![License](https://img.shields.io/github/license/drakeg/redirect-rescue)](LICENSE) [![Issues](https://img.shields.io/github/issues/drakeg/redirect-rescue)](https://github.com/drakeg/redirect-rescue/issues) [![PRs](https://img.shields.io/github/issues-pr/drakeg/redirect-rescue)](https://github.com/drakeg/redirect-rescue/pulls)

Offline website migration recovery. Early development: combined access log analysis and offline inventory matching; no interactive app yet.

Install dependencies with `python3 -m pip install -r requirements.txt` in a virtual environment. Run tests: `python3 -m unittest discover -s tests -v`.

Docker test runner: `docker build -t redirect-rescue-test . && docker run --rm redirect-rescue-test`.

Counts represent observed requests, not unique visitors. Query strings, IPs and user agents are not retained in results; query-specific migrations are not supported yet. Never commit real customer logs. See SPRINTS.md and BACKLOG.md.

Inventory: CSV with url and optional title/category, or sitemap XML; only explicitly authorized hosts. Ranking uses path similarity, shared components and numeric identifiers; titles/categories are stored but not yet scored. Scores are heuristics, not calibrated probabilities. Dependency notices in licenses/.

Exports: Apache virtual-host RewriteRule (requires mod_rewrite), Nginx server-context exact location snippets, and CSV. Only explicitly approved inventory destinations are emitted. Incoming queries are discarded. Encoded paths, destination queries and unsafe characters are rejected pending server-normalization tests. Preview and validate before deployment; live server compatibility not yet verified.
