# VANTAEON ecosystem integration contract v1

This is the first shared, transport-neutral contract for Micro Helper, JARVIS and VANTAEON OS. The JSON Schema in [contracts/v1/action-envelope.schema.json](../contracts/v1/action-envelope.schema.json) defines signed request metadata. It intentionally does not carry raw arguments, credentials, or user content; callers send a SHA-256 digest of canonicalized arguments and the receiver obtains the payload through its authenticated transport.

## Security invariants

1. **Authentication is separate from authorization.** A valid Ed25519 signature proves possession of a paired device key; it does not grant a capability.
2. **The receiver recomputes policy.** requested_risk is advisory and untrusted. The receiver maps the operation/resource to its own policy and may raise risk or deny it.
3. **No learned consent.** Personalization, prior approvals and usage patterns never authorize a new operation.
4. **Replay protection.** The receiver checks issued_at/expires_at, stores and rejects reused issuer-device/nonce pairs, and binds the signature to the exact audience, operation, resource and argument digest.
5. **Explicit approval.** Elevated actions require a short-lived, single-use approval reference bound to the exact request. Critical actions (payments, deletion, external sharing, installation, unknown code execution, security changes and deployment) remain denied unless a separately reviewed policy explicitly permits them and the user confirms the exact operation.
6. **Least privilege and audit.** Pairing grants named capabilities only. Revocation invalidates the device key/session. Audit events record identifiers, decision and digest metadata, never raw arguments, secrets or approval tokens.
7. **No direct bridge trust.** JARVIS local bridge and OS services must authenticate the peer and authorize every request; loopback binding alone is not authentication.

## Canonical signing input

Implementations must serialize the envelope without the signature member using RFC 8785 JSON Canonicalization Scheme, then sign the UTF-8 bytes with the paired Ed25519 private key. The receiver verifies the signature against the registered public key identified by signature.key_id, validates the argument digest, and only then evaluates its local policy. Do not invent a shared static key or store private keys in browser code.

## Risk mapping

| Risk | Default treatment |
|---|---|
| low | Allow only operations explicitly allowlisted as safe, bounded and reversible |
| elevated | Require fresh user confirmation bound to this exact request |
| critical | Deny by default; if enabled by a reviewed policy, require explicit confirmation and a separate high-assurance path |

## Rollout boundary

This commit adds the versioned contract and security requirements only. It does **not** claim that Ed25519 pairing, replay storage, cross-device transport, or end-to-end authorization are already implemented. Micro Helper remains the canonical owner of this contract until a dedicated VANTAEON repository is established. JARVIS and the OS must consume this version through adapters rather than copying or weakening the policy.
