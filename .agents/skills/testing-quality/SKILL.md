---
name: testing-quality
description: Select and report evidence for every LogicRegex change, including contract, regression, host and packaging tests.
---
# Testing quality

- Start with the smallest observable failure. Use synthetic input and explicit expected output. Test both success and rejection at each changed boundary.
- For array filtering, track positions through duplicates, preserve nested metadata, check both ordered partitions and assert that their counts sum to the input size. Test invalid final entries to catch partial results.
- For host work, test the registered provider and the actual action output. Keep simulated dispatch, local host, designer and Azure results separate.
- For tools, add at least one negative case for each new rejection rule. Run the checks in CONTRIBUTING.md and record skipped checks with a reason.
