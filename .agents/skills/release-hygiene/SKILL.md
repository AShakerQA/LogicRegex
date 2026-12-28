---
name: release-hygiene
description: Review scope, version progression, verification and rollback before a LogicRegex PR, tag or release.
---
# Release hygiene

- Keep ordinary PRs unreleased. Use only 0.x.y versions. Increment the patch for a compatible fix or the minor for new behavior and reset the patch. Record any workflow migration explicitly.
- Review changes against main. Report which checks passed and which require a real host. Avoid compatibility or performance claims without measurements.
- Before an authorized release, match the approved commit, project version, package metadata and intended tag. Inspect the actual package, test a clean install and prepare rollback instructions. Never overwrite an existing version.
- Keep publication credentials out of PR workflows. Treat merge, tag, NuGet publication and Azure deployment as separate actions.
