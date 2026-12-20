"""Run local checks first. Each optional service requires a separate explicit action."""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
import sys

from models import list_models, save_selection

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from engine import doctor

ACCOUNTS = {"app": "App sign-in", "picker": "App model picker", "cli": "CLI sign-in"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--test-speech", action="store_true", help="Send 'The Moon orbits Earth.' to EdgeTTS")
    action.add_argument("--list-models", action="store_true", help="Contact Copilot using CLI authentication")
    action.add_argument("--select-model", metavar="ID", help="Save a confirmed ID from the latest list offline")
    action.add_argument("--confirmed", nargs="+", choices=ACCOUNTS, help="Record participant confirmations")
    args = parser.parse_args()
    work = ROOT / "work"
    work.mkdir(exist_ok=True)
    state_file = work / "setup-state.json"
    state = {}
    if args.confirmed or args.test_speech or args.list_models or args.select_model is not None:
        if not state_file.is_file():
            parser.error("Run the offline check first.")
        state = json.loads(state_file.read_text(encoding="utf-8"))

    checks = doctor.local_checks()
    if args.confirmed:
        state["confirmed"] = sorted(set(state.get("confirmed", [])) | {ACCOUNTS[key] for key in args.confirmed})
    if args.test_speech:
        state["speech"] = asdict(doctor.speech_check(checks))
    if args.list_models:
        state.pop("model", None)
        state["choices"] = []
        try:
            choices = list_models(ROOT)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            print(f"Could not list models ({type(error).__name__}). Check your connection and Copilot access.", file=sys.stderr)
        else:
            state["choices"] = list(choices)
            print(json.dumps(choices, ensure_ascii=False, indent=2))
    model_file = work / "model.txt"
    if args.select_model is not None:
        try:
            save_selection(model_file, args.select_model, state.get("choices", []))
        except ValueError as error:
            parser.error(str(error))
        state["model"] = args.select_model

    sdk = None
    if "choices" in state:
        if not state["choices"]:
            sdk = doctor.Check("SDK model access", "—", doctor.ATTENTION, "Check your connection and Copilot access, then retry the model list.")
        elif "model" not in state:
            sdk = doctor.Check("SDK model access", "—", doctor.UNKNOWN, "Choose a model from the returned list.")
        elif not model_file.is_file() or model_file.read_text(encoding="utf-8") != state["model"] + "\n":
            sdk = doctor.Check("SDK model access", "—", doctor.ATTENTION, "Model file changed. Confirm your choice again.")
        else:
            sdk = doctor.Check("SDK model access", state["model"], doctor.READY, "Confirmed and saved in work/model.txt.")
    speech = doctor.Check(**state["speech"]) if "speech" in state else None
    page = work / "setup.html"
    page.write_text(doctor.report(checks, speech, sdk, state.get("confirmed", [])), encoding="utf-8")
    state_file.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(page.as_uri())
    blocked = False
    for row in [*checks.values(), speech, sdk]:
        if row is None:
            continue
        if row.status != doctor.READY or row in (speech, sdk):
            print(f"{row.name}: {row.status}. {row.action}")
        if row.status == doctor.ATTENTION or (row is not sdk and row.status != doctor.READY):
            blocked = True
    return int(blocked)


if __name__ == "__main__":
    venv = ROOT / ".venv"
    python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if python.is_file() and Path(sys.prefix).resolve() != venv.resolve() and Path(sys.executable) != python:
        sys.exit(subprocess.call([str(python), str(Path(__file__).resolve()), *sys.argv[1:]]))
    sys.exit(main())
