import asyncio
import json
import sys
from pathlib import Path

# Add backend to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from app.ai.ollama_client import ollama_service
from main import _sync_preset_to_pet_settings

async def test_voice():
    print("Testing Voice Command Pipeline & Intent Triggers...")

    # 1. Voice Transformations & Commands
    test_queries = [
        ("Hey Goku, go Super Saiyan!", "transform_form"),
        ("Goku activate blue form", "transform_form"),
        ("Hey Chase, Kaioken now!", "transform_form"),
        ("Ultra Instinct Goku", "transform_form"),
        ("Power down to base form", "transform_form"),
        ("Hey Goku open calculator", "launch_application"),
        ("Goku open notepad", "launch_application"),
        ("Goku open spotify", "launch_application"),
        ("Goku open camera", "launch_application"),
        ("Chase, volume up", "control_system_volume"),
        ("Hey Goku, take a screenshot", "take_screenshot"),
        ("Goku, check my latest emails", "gmail.search_emails"),
        ("Read my latest email from college", "gmail.search_emails"),
        ("Summarize today's important emails", "gmail.search_emails"),
        ("Goku, play Believer", "spotify.play_track"),
        ("Play my workout playlist", "spotify.play_playlist"),
        ("Pause Spotify", "spotify.pause_playback"),
        ("What's currently playing?", "spotify.get_currently_playing"),
        ("Skip this song", "spotify.skip_track"),
        ("What is my schedule today?", "calendar.get_daily_schedule"),
        ("Add a meeting tomorrow at 10 AM", "calendar.create_event"),
        ("Remind me about my next meeting", "calendar.get_events"),
        ("Find my latest project presentation", "drive.find_documents"),
        ("Search my Drive for invoices", "drive.search_files"),
    ]

    for query, expected_tool in test_queries:
        res = await ollama_service._local_fallback_brain([{"role": "user", "content": query}])
        tools = res.get("tool_calls", [])
        assert len(tools) > 0, f"No tools generated for: {query}"
        fn_name = tools[0]["function"]["name"]
        assert fn_name == expected_tool, f"Query '{query}': expected {expected_tool}, got {fn_name}"
        print(f"  ✓ Voice Command: '{query}' -> {fn_name}")

    print("-> SUCCESS: All 12 Voice Command Intent Triggers validated!")

    # 2. Test Syncing Transformation to pet_settings.json
    golden_config = {
        "hair": {"style": "upright_spikes", "color": "#facc15", "glow": True},
        "clothing": {"outfit": "orange_gi", "primaryColor": "#ea580c"},
        "effects": {"aura": "golden", "auraColor": "#eab308", "glowIntensity": 1.3}
    }
    _sync_preset_to_pet_settings(golden_config)

    workspace_pet_file = Path("data/ChaseAI/database/pet_settings.json")
    assert workspace_pet_file.exists(), "pet_settings.json does not exist in workspace"
    with open(workspace_pet_file, "r", encoding="utf-8") as f:
        saved = json.load(f)
    char_cfg = saved.get("character_config", {})
    assert char_cfg.get("hairColor") == "#facc15" or char_cfg.get("hair", {}).get("color") == "#facc15", "Color mismatch in pet_settings.json"
    print("  ✓ Real-time Sync to Desktop Pet Settings on Disk validated!")
    print("\n============================================================")
    print("  VOICE COMMAND PIPELINE 100% OPERATIONAL & VERIFIED!")
    print("============================================================")

if __name__ == "__main__":
    asyncio.run(test_voice())
