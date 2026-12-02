# Micro Helper hosted release validation

Before the hosted source is treated as the live release:

1. Run `.github/workflows/hosted-app-checks.yml` on this branch.
2. Require the inline JavaScript syntax checks, authenticated-route checks and guest-storage regression assertions to pass.
3. In an isolated browser profile, seed harmless sentinel values in both legacy guest-storage keys. While signed out, verify the privacy notice appears, no sentinel content is displayed, no new private records are written, and both old values remain unchanged.
4. Verify chat, memories, preferences, tasks, plans and reports return a sign-in-required state when signed out; then sign in and verify the cloud-backed features work.
5. Disable the network after the first visit and verify only the cached app shell and static assets load. Private records must remain locked and API responses must not be cached.
6. Deploy the `hosted-app/` snapshot to the existing AppDeploy app `micro-helper-ygeuyn` only after its usage limit permits deployment.
7. Require AppDeploy post-deploy QA to report zero frontend and network errors.
8. Verify sign-in, chat, persisted conversation history, user-owned memory and preferences, learning plans, task execution, web search, image generation/analysis/OCR, browser voice and two-client sync.
9. Keep the Android debug APK labeled as a test build until it points at the verified live release. It is not a Play Store release.

The GitHub source branch and the currently published AppDeploy snapshot are separate. A passing source check does not publish the hosted app. Physical Android and Windows acceptance must be recorded separately from CI.
