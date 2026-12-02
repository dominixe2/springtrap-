#!/usr/bin/env python3
"""Static consistency checks for the mirrored hosted Micro Helper source."""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "hosted-app"


def read(path: str) -> str:
    file = ROOT / path
    if not file.is_file():
        raise SystemExit(f"Missing hosted source file: {path}")
    return file.read_text(encoding="utf-8")


def extract_storage_keys(source: str, storage_name: str) -> set[str]:
    """Collect literal Storage API keys, including window/globalThis-qualified calls."""
    if storage_name not in {"localStorage", "sessionStorage"}:
        raise ValueError("Unsupported browser storage object.")
    qualifier = r"(?:window|globalThis)\s*\.\s*"
    pattern = re.compile(
        rf"\b(?:{qualifier})?{storage_name}\s*\.\s*"
        r"(?:getItem|setItem|removeItem)\s*\(\s*(['\"])(.*?)\1"
    )
    return {key for _, key in pattern.findall(source)}


def uses_storage_bracket_notation(source: str, storage_name: str) -> bool:
    """Reject bracket access because a static key allowlist cannot inspect it safely."""
    if storage_name not in {"localStorage", "sessionStorage"}:
        raise ValueError("Unsupported browser storage object.")
    return bool(re.search(
        rf"\b(?:(?:window|globalThis)\s*\.\s*)?{storage_name}\s*\[",
        source,
    ))


def main() -> None:
    package = json.loads(read("package.json"))
    manifest = json.loads(read("public/manifest.webmanifest"))
    tests = json.loads(read("tests/tests.json"))
    cron = json.loads(read("cron.json"))
    backend = read("backend/index.ts")
    html = read("index.html")
    read("src/main.ts")
    read("src/styles.css")
    service_worker = read("public/sw.js")
    read("public/icon.svg")

    assert package["name"], "package.json must have a package name"
    assert manifest["lang"] == "cs-CZ", "PWA must declare Czech locale"
    assert manifest["start_url"] == "/" and manifest["scope"] == "/"
    assert '<link rel="manifest" href="/manifest.webmanifest"' in html
    assert "https://html.duckduckgo.com/html/?q=" in backend, "Search must use a fixed upstream URL"
    assert "new URL(data.url" not in backend, "Backend must not fetch arbitrary client-provided URLs"
    assert "client.image.resizeIfNeeded" in html, "Image uploads must be resized before AI calls"
    assert "POST /api/v1/tasks/:id/run" in backend, "Saved AI tasks need an executable backend route"
    assert "thinkingMode = data.thinkingMode" in backend, "Chat must honor the selected response depth"

    # Signed-out guest mode must fail closed for private records. Legacy values are
    # intentionally left untouched for a future explicit, reversible vault migration.
    for legacy_key in ("micro_helper_local_v1", "micro_helper_offline_v1"):
        assert legacy_key not in html, f"Hosted UI must not read or write legacy key {legacy_key}"
    for forbidden in ("const localApi", "readLocal", "writeLocal", "window.fetch = async", "importLocalData"):
        assert forbidden not in html, f"Legacy guest storage path returned: {forbidden}"
    assert "privateDataNotice" in html and "Soukromá data jsou uzamčena" in html
    assert "privateDataError(401" in html and "privateDataError(503" in html
    assert "'Cache-Control': 'no-store'" in html
    if uses_storage_bracket_notation(html, "localStorage"):
        raise SystemExit("Bracket-based localStorage access is not allowed by the static key policy")
    storage_keys = extract_storage_keys(html, "localStorage")
    unexpected_storage = sorted(storage_keys - {"mh_name", "mh_model"})
    if unexpected_storage:
        raise SystemExit(f"Unexpected private or unknown localStorage keys: {unexpected_storage}")

    # sessionStorage may contain only the short-lived Windows pairing token.
    if uses_storage_bracket_notation(html, "sessionStorage"):
        raise SystemExit("Bracket-based sessionStorage access is not allowed by the static key policy")
    session_storage_keys = extract_storage_keys(html, "sessionStorage")
    unexpected_session = sorted(session_storage_keys - {"mh_windows_session"})
    if unexpected_session:
        raise SystemExit(
            f"Unexpected private or unknown sessionStorage keys: {unexpected_session}"
        )

    # Private account routes must pass through the authenticated apiFetch wrapper.
    # Direct fetch is reserved for the separate relay pairing/revocation endpoints.
    direct_fetch_args = re.findall(r"\bfetch\s*\(\s*([^,)]{1,220})", html)
    private_routes = re.compile(
        r"/(?:api/)?v1/(?:status|profile|memories|preferences|conversations|tasks|reports|learning|chat|search|images)(?:/|['?]|$)"
    )
    bypasses = [
        argument.strip()
        for argument in direct_fetch_args
        if private_routes.search(argument) and not argument.lstrip().startswith("relay")
    ]
    if bypasses:
        raise SystemExit(
            f"Private API calls bypass authenticated apiFetch: {bypasses}"
        )

    api_fetch_match = re.search(
        r"const apiFetch = async \(path, init = \{\}\) => \{(.*?)\n      \};",
        html,
        flags=re.DOTALL,
    )
    if not api_fetch_match:
        raise SystemExit("Authenticated apiFetch wrapper is missing")
    api_fetch_body = api_fetch_match.group(1)
    client_guard = api_fetch_body.find("if (!client)")
    user_guard = api_fetch_body.find("if (!signedInUser)")
    request_dispatch = api_fetch_body.find("client.api[method]")
    if not (
        0 <= client_guard < request_dispatch
        and 0 <= user_guard < request_dispatch
    ):
        raise SystemExit("Private API request can run before client and user guards")
    if (
        "privateDataError(401" not in api_fetch_body
        or "privateDataError(503" not in api_fetch_body
        or html.count("'Cache-Control': 'no-store'") < 2
    ):
        raise SystemExit("Private API success and error responses must both be no-store")
    assert "url.pathname.startsWith('/api/')" in service_worker
    assert "url.pathname.startsWith('/v1/')" in service_worker

    for control in ("generateImage", "analyzeImage", "readImageText"):
        assert f"getElementById('{control}')" in html, f"Missing image studio control: {control}"
    for route in ("/v1/images/generate", "/v1/images/analyze", "/v1/images/ocr", "/v1/tasks/"):
        assert route in html, f"Missing user-facing workflow for {route}"

    required_coverage = {
        "AI image generation",
        "image analysis",
        "image OCR",
        "AI task execution endpoint",
        "persisted task result",
        "guest-mode private data fail-closed",
        "legacy local data preservation without automatic reads",
        "no plaintext private records in localStorage/sessionStorage",
    }
    covered = {name for item in tests for name in item.get("covers", [])}
    if not required_coverage.issubset(covered):
        raise SystemExit(f"Missing QA coverage: {sorted(required_coverage - covered)}")

    routes = re.findall(r'"(?:GET|POST|PUT|PATCH|DELETE) /api/[^"]+"\s*:\s*\[([^\]]{0,240})', backend)
    if not routes:
        raise SystemExit("No API routes found in hosted backend")
    unprotected = [route for route in routes if "requireAuth()" not in route]
    if unprotected:
        raise SystemExit(f"Found API route without requireAuth(): {len(unprotected)}")

    sanity = [item for item in tests if item.get("sanity") is True]
    if len(sanity) != 1:
        raise SystemExit("Exactly one hosted QA scenario must be marked sanity=true")
    for item in tests:
        if not item.get("name") or not item.get("description") or not item.get("covers") or not item.get("steps") or not item.get("expected"):
            raise SystemExit("Each QA scenario needs name, description, covers, steps and expected")

    if not any(item.get("handler") == "dailyReviewHandler" for item in cron):
        raise SystemExit("Daily review cron handler is missing")

    scripts = re.findall(r"<script>(.*?)</script>", html, flags=re.DOTALL)
    if not scripts:
        raise SystemExit("No inline browser scripts found")
    with tempfile.TemporaryDirectory(prefix="micro-helper-") as tmp:
        for index, script in enumerate(scripts):
            path = Path(tmp) / f"inline-{index}.js"
            path.write_text(script, encoding="utf-8")
            subprocess.run(["node", "--check", str(path)], check=True)

    print(f"Hosted source checks passed: {len(tests)} QA scenarios, {len(routes)} authenticated API routes, {len(scripts)} inline scripts.")


if __name__ == "__main__":
    main()
