# VANTAEON Action Envelope v1

Status: **contract proposal; not yet an enabled transport or authorization implementation**.

This contract lets Micro Helper, JARVIS and (later) VANTAEON OS exchange an action request without sharing process memory or trusting model output. Repositories remain separate. A receiving OS service must not accept direct bridge access until pairing, signature verification, replay protection and server-side authorization are implemented.

## Wire rules

- UTF-8 JSON validated against `contracts/vantaeon-action-envelope.v1.schema.json`.
- Sign the RFC 8785 JSON Canonicalization Scheme representation of the envelope with the `signature` member omitted. Use Ed25519; resolve `key_id` only from a locally trusted, explicitly paired device registry.
- Verify signature, issuer, exact audience, issued/expiry window (maximum lifetime 60 seconds), and a one-time nonce before dispatch. Reject clock-skew outside the receiver's documented tolerance. Persist consumed nonces for at least the full acceptance window.
- Reject unknown protocol versions, unknown fields, duplicate JSON keys, malformed UUIDs, oversized payloads and untrusted key IDs. Never fall back to unsigned mode.
- TLS protects transport; it does not replace message signatures or authorization.

## Authorization

The receiver independently maps `action.name` to a registered tool and checks the requested capability against a revocable grant scoped to issuer, device, tool and operation. The sender's risk label is advisory only; the receiver computes risk itself.

- `read` may run only when an explicit read grant exists.
- `create` and `update` require a matching grant; non-trivial changes require a short-lived confirmation bound to request ID, action name and a digest of normalized arguments.
- `send`, `share`, `delete`, `execute`, `install`, `security` and `deploy` are denied by default and require an explicit interactive approval policy. A model, memory, learned preference or previous approval cannot mint or widen a grant.
- Payments, credential access, destructive operations, unknown code execution and security changes remain denied unless a separately reviewed product flow authorizes the exact operation.

## Response and audit

Receivers return a separate response with request ID and one of `accepted`, `needs_confirmation`, `denied`, `expired`, `replayed`, `invalid_signature`, `invalid_request` or `completed`. `accepted` is not `completed`. Audit records contain request ID, issuer/key ID, action name, decision, timestamp and reason code only; never arguments, secrets, transcripts or private payloads.

## Rollout gates

1. Schema validation and negative tests (unknown fields, expired envelope, wrong audience, duplicate nonce, invalid signature).
2. Pairing/key rotation/revocation tests.
3. Authorization tests proving the receiver—not the model or sender—decides permissions.
4. Contract tests in Micro Helper and JARVIS using shared fixtures.
5. OS-side authenticated service and QEMU integration only after gates 1–4 pass.

Until then, this file is documentation/schema only. Do not connect the JARVIS local bridge to an OS control socket.
