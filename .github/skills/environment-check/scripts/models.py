"""List SDK models without drafting and save only a participant-confirmed ID."""
import json
from pathlib import Path
import subprocess


def list_models(root):
    result = subprocess.run(
        ["node", "engine/director.mjs", "--list"], cwd=root, timeout=60,
        capture_output=True, text=True, encoding="utf-8", check=True,
    )
    models = json.loads(result.stdout)
    if not isinstance(models, list) or not models:
        raise ValueError("No SDK models returned")
    choices = {}
    for item in models:
        model = item.get("id") if isinstance(item, dict) else None
        if not isinstance(model, str) or not model or not model.isprintable() or any(c.isspace() for c in model):
            raise ValueError("Invalid SDK model ID")
        choices[model] = item.get("name") or model
    return choices


def save_selection(path: Path, model: str, choices):
    if not model or model not in choices or not model.isprintable() or any(c.isspace() for c in model):
        raise ValueError("Select an exact ID from the latest successful SDK list.")
    temporary = path.with_suffix(".txt.tmp")
    temporary.write_text(model + "\n", encoding="utf-8")
    temporary.replace(path)
    if path.read_text(encoding="utf-8") != model + "\n":
        raise OSError("Could not verify the saved model ID.")
