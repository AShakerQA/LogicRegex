---
name: nuget-packaging
description: Design or inspect LogicRegex NuGet package contents, SDK pack configuration, dependencies and clean consumer installation.
---
# NuGet packaging

1. Keep projects non-packable by default. Opt in only intended packages. Use narrow includes for any packaged README, license or icon. Avoid repository-wide globs.
2. Account for every assembly. A project reference can produce a NuGet dependency. Prove that the matching core ships in the extension or is independently resolvable. Never hide a required dependency merely to reduce size.
3. Run `python3 scripts/check_package.py PATH_TO_NUPKG --tfm TARGET_FRAMEWORK` on each unsigned extension package. Review any new asset or metadata requirement before updating the allowlist. Check the dependency graph and licensing separately.
4. Restore the exact package from a local feed with an empty cache into a clean example app. Check the host loads the provider after restart. Measure the package and the difference in the final host deployment ZIP against an equivalent baseline.
