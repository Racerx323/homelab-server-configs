# Apache2 move result

Accepted locally on December 10, 2026.

| Criterion | Result | Evidence |
| --- | --- | --- |
| AC-001 | Pass | All 13 paths retain their Git modes. Twelve files match their source Git blobs, including every vhost, script and test. The ACL runbook now identifies the server checkout for the fixture mount. |
| AC-002 | Pass | The ten-repository audit covered tracked and nonignored untracked artifacts, including hidden configuration and symlinks. All 27 checked component links resolve in the workspace. The native Munin fixture can read the relocated vhost through its workspace mount. |
| AC-003 | Pass | Eight Apache ACL tests and the Munin scaffold suite passed locally. Both workflow files passed actionlint, and both pre-commit configurations validated. |

Native systemd/Podman scenarios and live deployment were outside this repository relocation. Historical deployment receipts still describe their original operations.
