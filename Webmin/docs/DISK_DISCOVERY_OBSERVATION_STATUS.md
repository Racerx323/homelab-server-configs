# Webmin 2.670 disk discovery history

The pilot ended in October 2026. Its patches are obsolete. Do not replay
the trials or apply their Perl changes to another release. Use the
[package and recovery checks](DISK_DISCOVERY_UPGRADES.md) for future work.

The September 29 observer failed to parse an empty container. The corrected
October 4–5 run passed independent review on October 6. Across 1,437 samples
the observed disk and temperature updates continued without a counter increase.
The observer stopped. This establishes one configuration over one day.
It cannot accept Nautobot or Restic storage or prove later versions fixed.

The [diagnosis](DISK_DISCOVERY_DIAGNOSIS.md) explains the counter.
[Upstream issue 2869](https://github.com/webmin/webmin/issues/2869) records
the separate proposed fix. The original patch, sanitized results, procedures
and publication record remain in Git at
`e43d647a06a24583205e3ea3cb07a86a2667c7ae` under `Webmin/`.
Keep private receipts and version-matched recovery copies under their existing
retention rules.
