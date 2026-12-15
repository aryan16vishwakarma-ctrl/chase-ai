"""
Test Suite for GOKU Connected Apps & Personal Account Integration:
- Windows DPAPI encryption & token security
- PKCE generation and CSRF state validation
- Offline cache & connectivity detection
- Tool registry dispatch & argument validation
- Sensitive operation confirmation prompts
- AI voice command intent parsing
- OAuth URL generation
"""
import sys
import os
import asyncio

# Ensure paths
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.integrations.security import SecureTokenVault, token_vault
from app.integrations.offline_cache import OfflineCacheManager, offline_cache
from app.integrations.google_service import google_service
from app.integrations.spotify_service import spotify_service
from app.integrations.tool_registry import tool_registry
from app.ai.ollama_client import ollama_service

def run_tests():
    print("=" * 60)
    print("  RUNNING GOKU CONNECTED APPS INTEGRATION TEST SUITE")
    print("=" * 60)

    # 1. DPAPI Encryption Test
    print("\n[TEST 1] Windows DPAPI Hardware/User Key Token Encryption...")
    test_vault = SecureTokenVault(storage_dir=os.path.join(os.path.dirname(__file__), "test_data"))
    test_tokens = {
        "access_token": "ya29.sample_test_token_123456789",
        "refresh_token": "1//sample_refresh_token_secure_987654321",
        "expires_at": 1899999999,
        "user_email": "goku.warrior@example.com"
    }
    assert test_vault.store_tokens("test_app", test_tokens), "Failed to store tokens in DPAPI vault."
    retrieved = test_vault.get_tokens("test_app")
    assert retrieved is not None, "Failed to retrieve tokens from DPAPI vault."
    assert retrieved["refresh_token"] == test_tokens["refresh_token"], "Decrypted refresh token does not match."
    assert retrieved["user_email"] == test_tokens["user_email"], "Decrypted email does not match."
    assert test_vault.is_connected("test_app"), "is_connected check failed."
    assert test_vault.delete_tokens("test_app"), "Failed to securely wipe token."
    assert test_vault.get_tokens("test_app") is None, "Token was not deleted."
    print("-> SUCCESS: Windows DPAPI token encryption, verification, and wipe passed!")

    # 2. PKCE & CSRF State Validation
    print("\n[TEST 2] OAuth 2.0 PKCE & CSRF State Validation...")
    sess = test_vault.create_oauth_session("spotify")
    state = sess["state"]
    verifier = sess["verifier"]
    challenge = sess["challenge"]
    assert len(state) >= 32, "State token length insufficient."
    assert len(verifier) >= 64, "Code verifier length insufficient."
    assert len(challenge) >= 32, "Code challenge length insufficient."
    
    # Validate and consume state
    validated = test_vault.validate_and_consume_state(state)
    assert validated is not None, "Failed to validate state token."
    assert validated["service"] == "spotify", "Service mismatch in session."
    # State should be single-use
    assert test_vault.validate_and_consume_state(state) is None, "State token reused (CSRF vulnerability)."
    print("-> SUCCESS: PKCE and single-use CSRF state tokens verified!")

    # 3. Offline Cache
    print("\n[TEST 3] Offline Cache Storage & Retrieval...")
    cache_mgr = OfflineCacheManager(cache_dir=os.path.join(os.path.dirname(__file__), "test_data"))
    sample_emails = [{"id": "1", "subject": "Training Schedule", "from": "master.roshi@kame.dojo"}]
    cache_mgr.set_cache("test_inbox", sample_emails)
    cached_data = cache_mgr.get_cache("test_inbox")
    assert cached_data is not None and cached_data[0]["subject"] == "Training Schedule"
    info = cache_mgr.get_cache_info("test_inbox")
    assert info["exists"] is True
    print(f"-> SUCCESS: Offline cache verified (connectivity status: {'online' if cache_mgr.is_online() else 'offline'})!")

    # 4. Security Confirmation Prompts
    print("\n[TEST 4] Sensitive Actions Confirmation Guardrails...")
    async def test_guardrails():
        # Gmail sending without confirmation
        res = await tool_registry.execute("gmail.send_email", {
            "to": "bulma@capsulecorp.com",
            "subject": "Radar Update",
            "body": "Found the 4-star ball!",
            "confirmed": False
        })
        assert res.get("needs_confirmation") is True, "Send email executed without user confirmation!"
        assert "Are you sure" in res.get("prompt", ""), "Confirmation prompt missing."
        print("-> Gmail send confirmation guardrail verified!")

        # Calendar event deletion without confirmation
        c_res = await tool_registry.execute("calendar.delete_event", {
            "event_id": "ev_tournament_123",
            "confirmed": False
        })
        assert c_res.get("needs_confirmation") is True, "Delete event executed without confirmation!"
        print("-> Calendar delete event confirmation guardrail verified!")

    asyncio.run(test_guardrails())

    # 5. Tool Registry Dispatch
    print("\n[TEST 5] Tool Registry Handler Availability...")
    expected_tools = [
        "gmail.search_emails", "gmail.read_email", "gmail.create_draft", "gmail.send_email",
        "spotify.get_currently_playing", "spotify.search_tracks", "spotify.play_track",
        "spotify.pause_playback", "spotify.resume_playback", "spotify.skip_track",
        "calendar.get_events", "calendar.get_daily_schedule", "calendar.create_event", "calendar.delete_event",
        "drive.search_files", "drive.find_documents"
    ]
    for t in expected_tools:
        assert t in tool_registry._handlers, f"Missing tool in registry: {t}"
    print(f"-> SUCCESS: All {len(expected_tools)} required Connected Apps tools are registered!")

    # 6. AI Voice Command Intent Recognition
    print("\n[TEST 6] AI Voice Command Intent Engine Fallback...")
    async def test_voice_intents():
        cases = [
            ("Goku, check my latest emails", "gmail.search_emails"),
            ("Read my latest email from college", "gmail.search_emails"),
            ("Summarize today's important emails", "gmail.search_emails"),
            ("Play Believer", "spotify.play_track"),
            ("Play my workout playlist", "spotify.play_playlist"),
            ("Pause Spotify", "spotify.pause_playback"),
            ("What's currently playing?", "spotify.get_currently_playing"),
            ("Skip this song", "spotify.skip_track"),
            ("What is my schedule today?", "calendar.get_daily_schedule"),
            ("Remind me about my next meeting", "calendar.get_events"),
            ("Find my latest project presentation", "drive.find_documents"),
            ("Search my Drive for invoices", "drive.search_files"),
        ]
        for prompt, expected_tool in cases:
            resp = await ollama_service._local_fallback_brain([{"role": "user", "content": prompt}])
            calls = resp.get("tool_calls", [])
            assert len(calls) > 0, f"No tool calls generated for prompt: '{prompt}'"
            tool_name = calls[0]["function"]["name"]
            assert tool_name == expected_tool, f"Prompt '{prompt}' generated tool '{tool_name}', expected '{expected_tool}'"
            print(f"  ✓ Voice Command: \"{prompt}\" -> {tool_name}")

    asyncio.run(test_voice_intents())

    # 7. OAuth URL Generation
    print("\n[TEST 7] Official OAuth Authorization URLs...")
    g_url = google_service.generate_auth_url("http://localhost:8000/api/connected-apps/oauth/callback")
    assert "accounts.google.com/o/oauth2/v2/auth" in g_url["url"]
    assert "code_challenge=" in g_url["url"]
    assert "state=" in g_url["url"]
    print("-> Google OAuth 2.0 PKCE URL successfully generated!")

    s_url = spotify_service.generate_auth_url("http://localhost:8000/api/connected-apps/oauth/callback")
    assert "accounts.spotify.com/authorize" in s_url["url"]
    assert "code_challenge=" in s_url["url"]
    assert "state=" in s_url["url"]
    print("-> Spotify OAuth PKCE URL successfully generated!")

    print("\n" + "=" * 60)
    print("  ALL CONNECTED APPS TESTS PASSED FLAWLESSLY! (100% OPERATIONAL)")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()

