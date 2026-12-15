"""
Standalone Python Voice & Microphone Diagnostic CLI for CHASE Voice Engine 2.0.
Run: python backend/voice_diag.py [--live]
"""
import argparse
import pathlib
import sys

BACKEND_DIR = pathlib.Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.voice.diagnostics import run_all_diagnostics


def main():
    parser = argparse.ArgumentParser(description="CHASE Offline Voice Engine 2.0 Diagnostics")
    parser.add_argument("--live", action="store_true", help="Record 1s live audio from microphone")
    args = parser.parse_args()

    print("\n=== CHASE OFFLINE VOICE ENGINE 2.0 — 12-STAGE DIAGNOSTICS ===\n")
    report = run_all_diagnostics(run_live_mic_tests=args.live)
    for item in report["results"]:
        badge = "[PASS]" if item["passed"] else "[FAIL]"
        print(f"TEST {item['id']:02d} {badge} {item['name']}: {item['detail']}")
        if not item["passed"]:
            if item.get("error"):
                print(f"        Error: {item['error']}")
            if item.get("suggestion"):
                print(f"        Fix:   {item['suggestion']}")
    print(f"\nSummary: {report['passed_count']}/{report['total']} stages passed.\n")


if __name__ == "__main__":
    main()
