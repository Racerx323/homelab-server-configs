# Apache2 repository move

Move the Apache2 component from monitoring and observability into the server configuration repository. Munin remains in its existing repository.

| Criterion | Local acceptance |
| --- | --- |
| AC-001 | Preserve all 13 paths and Git modes, including the vhosts, transaction code, and fixtures. |
| AC-002 | Audit the ten requested repositories, update ownership and resolve links and fixture inputs. |
| AC-003 | Transfer the Apache offline hook and CI step, validate their definitions, and run the Apache and Munin suites. |

The source repository's Git index provides the pre-move files. This change covers repository ownership and local qualification.
