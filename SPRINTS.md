# Redirect Rescue — Sprint plan

Status: engine increments under active development; see execution evidence below. Time boxes are targets in active engineering hours, not promises or waiting periods. Start the next ready task immediately; parallelize independent work. Morgan owns coordination, Bob technical delivery. No routine approval gates.

| Sprint | Target | Scope | Exit evidence |
|---|---|---|---|
| 0 | 2 hours | Django/Postgres scaffold, Docker Compose, secure one-time owner setup, login/logout, revocation, delegated roles, admin and branding settings | Bootstrap concurrency, role denial, persistence and restart tests; local health check |
| 1A | 90 minutes | Combined Apache/Nginx log parser, limits, privacy, 404/410 aggregation, synthetic fixtures | Tests for repeated requests, dates, malformed records, redaction |
| 1B | 90 minutes | Sitemap/CSV inventory, URL preservation, RapidFuzz ranking and explanations | Ambiguous candidates, authorized destinations, normalization tests |
| 1C | 90 minutes | Explicit approval, conflict/loop/chain checks, Apache/Nginx/CSV exports | Approved-only exports, escaping, conflict tests |
| 2A | 2 hours | Workspace isolation, projects, upload/history and review UI | Two-workspace authorization and end-to-end workflow tests |
| 2B | 90 minutes | Branded printable report, safe CSV, responsive review UX | Desktop/mobile inspection and report validation |
| 3A | 2 hours | Real isolated Apache/Nginx redirect tests, assessment comparison, processing limits | Actual server syntax and HTTP redirect checks, comparison tests |
| 3B | 90 minutes | Clean-install demo, deployment docs, license notices, pilot proposal | Reproducible Docker demo, recorded timings, documented compatibility gaps |

Sprint 0 and 1 engine work can proceed in parallel; no usable interactive deployment before Sprint 0 passes. At each time-box boundary split unfinished work into explicit follow-up tasks, retaining all acceptance gates. Do not mark complete without evidence. Update this file and BACKLOG.md in each PR. Build, deploy locally, test, fix, retest, continue. No paid services, public deployment, outreach, or automatic production redirects.

Definition of done: reviewable PR, passing relevant tests and CI, updated docs, verified deployment claims only, explicit blockers and next ready work. Pilot price hypothesis: $249; no claimed validation.

## Execution evidence
- 1A: initial parser implemented; four local unit tests passed. Docker image built and all four tests passed on Python 3.13; CI passed for initial parser PR. Remaining: independent fixtures and broader format coverage.
- 0 and 2A–3B: not yet implemented.

- 1B: bounded inventory import and ranked candidate explanations implemented; eight combined tests passed in Docker. Title scoring, approved mapping history and query-specific matching remain outstanding.

- 1C: approved-only exact-path Apache, Nginx and CSV export implementation; conflict, chain and loop rejection; 13 combined Docker tests passed. Live server verification and encoded/query-specific mappings remain outstanding.
