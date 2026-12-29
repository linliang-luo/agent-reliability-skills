---
name: client-config-delivery-check
description: "Verify an importable app configuration, profile or subscription link against the exact target client before delivery so the user receives one tested artifact and exact import steps."
---

# Client configuration delivery check

## Pin down the target

- Identify the exact app, platform, client version or core, and import method before building the artifact. Treat a different client or core as a different compatibility target.

- Record the expected result before testing, including the profile name, default selection, update behavior and the harmless operation that proves it works.

- Treat credential-bearing files and subscription links as secrets. Use the least exposed delivery route the user approved, and never place them in a public paste, public gist or reusable log.

## Validate before delivery

- Parse the final artifact with the target format and run the target core validator when one is available. Prefer the same core version the user will run.

- Fetch a subscription or hosted profile the way the client will fetch it, without relying on an existing browser login. Check the response status, content type, redirects and parsed body.

- Run a harmless connection or dry-run test when the profile supports one. Verify the expected endpoint, egress or feature without printing embedded credentials.

- Check expiry, refresh interval, naming and default selections in the final artifact rather than in an earlier draft.

- Fix any failed check and rerun the full gate before delivery. Do not send a series of untested variants for the user to try.

- State any check that could not be reproduced outside the target device. Do not present a local parse or fetch test as proof that the device import already succeeded.

## Hand over one tested artifact

- Send one primary tested artifact or link with exact import steps for the identified client. Include a fallback only when that fallback passed the same checks.

- Summarize what was tested, including the client or core version, fetch result, parse result and connection result. Name the remaining device-only step plainly.

- Give the expiry, revocation or rotation path without repeating the secret value.

- Ask for the exact error text or screenshot and client version if the import still fails. Reproduce that error locally and change one variable at a time before sending a replacement.


