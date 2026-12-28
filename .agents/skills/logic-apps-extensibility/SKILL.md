---
name: logic-apps-extensibility
description: Build, diagnose or review a Standard service provider, startup registration, designer metadata or workflow bindings.
---
# Logic Apps extensibility

1. Test registration in a disposable NuGet-based Logic Apps Standard host. Confirm the SDK creates extension discovery metadata and the host loads the intended assembly after a cold restart.
2. Trace startup registration to the service ID, the operation manifest and runtime dispatch. Keep the provider action-only. Verify the generated workflow and connection configuration against the installed SDK.
3. Test a credential-free configuration. If an empty connection is rejected, use a meaningful non-secret limit with a hard upper bound. Never introduce dummy credentials.
4. Check typed designer tokens, save and reopen a workflow, then run it. Capture sanitized evidence and verify an absent provider is detected in a clean control. Record portal verification separately.
