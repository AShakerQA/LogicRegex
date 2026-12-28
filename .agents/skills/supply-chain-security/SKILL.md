---
name: supply-chain-security
description: Review LogicRegex dependency, CI, NuGet source, package provenance and release workflow changes.
---
# Supply chain security

- Check the identity and source of each dependency. Review direct and transitive changes, licensing, lockfile diffs and vulnerability results. Report audit outages as unverified. Keep application and test restores reproducible.
- Pin external actions to verified full commit SHAs from the upstream project. Use read-only permissions for PR jobs, no persisted checkout token and no deployment secrets. Keep untrusted input out of shell source.
- Verify any new feed and restrict private IDs to the intended source. For a local consumer test, isolate NuGet caches and prevent a public package from satisfying the local package ID.
- Keep publication separate from untrusted builds. Check the artifact digest against the reviewed build before publishing. Record any unresolved advisories and their runtime relevance.
