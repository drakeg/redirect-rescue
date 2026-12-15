# Redirect Rescue
[![CI](https://github.com/drakeg/redirect-rescue/actions/workflows/ci.yml/badge.svg)](https://github.com/drakeg/redirect-rescue/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)](https://www.python.org/) [![Docker](https://img.shields.io/badge/Docker-test%20image-blue?logo=docker)](https://www.docker.com/)
[![License](https://img.shields.io/github/license/drakeg/redirect-rescue)](LICENSE) [![Issues](https://img.shields.io/github/issues/drakeg/redirect-rescue)](https://github.com/drakeg/redirect-rescue/issues) [![PRs](https://img.shields.io/github/issues-pr/drakeg/redirect-rescue)](https://github.com/drakeg/redirect-rescue/pulls)

Offline website migration recovery. Early development: combined access log analysis only; no interactive app yet.

Run tests: `python3 -m unittest discover -s tests -v`.

Docker test runner: `docker build -t redirect-rescue-test . && docker run --rm redirect-rescue-test`.

Counts represent observed requests, not unique visitors. Query strings, IPs and user agents are not retained in results; query-specific migrations are not supported yet. Never commit real customer logs. See SPRINTS.md and BACKLOG.md.
