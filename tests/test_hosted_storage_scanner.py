from __future__ import annotations

import pytest

from scripts.verify_hosted_app import (
    extract_storage_keys,
    uses_storage_bracket_notation,
)


def test_local_storage_scanner_detects_direct_window_and_global_this_calls():
    html = """
    localStorage.getItem('mh_name');
    window.localStorage.setItem("mh_model", "FAST");
    globalThis.localStorage.removeItem('legacy_private');
    """

    assert extract_storage_keys(html, "localStorage") == {
        "mh_name",
        "mh_model",
        "legacy_private",
    }


def test_session_storage_scanner_detects_qualified_pairing_token_access():
    html = """
    sessionStorage.getItem('mh_windows_session');
    window.sessionStorage.removeItem("mh_windows_session");
    """

    assert extract_storage_keys(html, "sessionStorage") == {"mh_windows_session"}


def test_storage_scanner_rejects_uninspectable_bracket_access():
    assert uses_storage_bracket_notation(
        "window.localStorage['private_data']", "localStorage"
    )
    assert uses_storage_bracket_notation(
        "globalThis.sessionStorage[key]", "sessionStorage"
    )
    assert not uses_storage_bracket_notation(
        "localStorage.getItem('mh_name')", "localStorage"
    )


def test_storage_scanner_rejects_unknown_storage_objects():
    with pytest.raises(ValueError):
        extract_storage_keys("localStorage.getItem('x')", "indexedDB")
    with pytest.raises(ValueError):
        uses_storage_bracket_notation("sessionStorage['x']", "cookies")
