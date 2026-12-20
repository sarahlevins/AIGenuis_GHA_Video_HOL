"""Check local prerequisites offline unless a speech test is requested."""
import argparse
import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone
from html import escape
from importlib import metadata
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
READY, MISSING, ATTENTION, UNKNOWN = "Ready", "Missing", "Needs attention", "Not checked"


@dataclass
class Check:
    name: str
    version: str
    status: str
    action: str


def command_version(*args):
    result = subprocess.run(args, capture_output=True, text=True, timeout=6, check=True)
    match = re.search(r"\b[vn]?(\d+(?:\.\d+)+)", result.stdout or result.stderr)
    if not match:
        raise ValueError("No version detected")
    return match.group(1)


def browser_version():
    if sys.platform == "darwin":
        for folder in (Path("/Applications"), Path.home() / "Applications"):
            for name in ("Google Chrome", "Chromium"):
                info = folder / f"{name}.app/Contents/Info.plist"
                if info.is_file():
                    return plistlib.loads(info.read_bytes())["CFBundleShortVersionString"]
    if sys.platform == "win32":
        chrome = shutil.which("chrome") or shutil.which("chromium")
        for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            if key in os.environ and not chrome:
                for name in ("Google/Chrome", "Chromium"):
                    path = Path(os.environ[key]) / name / "Application/chrome.exe"
                    if path.is_file():
                        chrome = str(path)
                        break
        if chrome:
            literal = chrome.replace("'", "''")
            return command_version("powershell.exe", "-NoProfile", "-Command",
                                   f"(Get-Item -LiteralPath '{literal}').VersionInfo.ProductVersion")
    else:
        for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
            if path := shutil.which(name):
                return command_version(path, "--version")
    return None


def inspect_version(name, probe, action, minimum=None, expected=None):
    try:
        version = probe()
        if version is None:
            return Check(name, "—", MISSING, action)
        if not isinstance(version, str) or not version:
            raise ValueError("Invalid version")
        if minimum and tuple(map(int, version.split(".")[:2])) < minimum:
            return Check(name, version, ATTENTION, action)
        if expected and version != expected:
            return Check(name, version, ATTENTION, action)
        return Check(name, version, READY, "No action needed.")
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError,
            plistlib.InvalidFileException, metadata.PackageNotFoundError):
        return Check(name, "—", ATTENTION, "Version check failed. " + action)


def npm_version(package):
    manifest = ROOT / "node_modules" / package / "package.json"
    if manifest.is_file():
        return json.loads(manifest.read_text(encoding="utf-8"))["version"]
    return None


def edge_version():
    if not importlib.util.find_spec("edge_tts"):
        return None
    return metadata.version("edge-tts")


def local_checks():
    checks = {
        "python>=3.11": inspect_version("Python ≥3.11", lambda: sys.version.split()[0],
                                        "Use Python 3.11 or later.", minimum=(3, 11)),
        "chrome": inspect_version("Chrome or Chromium", browser_version,
                                  "Check the browser installation and PATH."),
    }
    for tool, label in (("git", "Git"), ("node", "Node.js ≥22.19"), ("npm", "npm"),
                        ("ffmpeg", "FFmpeg"), ("ffprobe", "ffprobe"), ("copilot", "Copilot CLI")):
        executable = os.environ.get("COPILOT_CLI_PATH", tool) if tool == "copilot" else tool
        path = shutil.which(executable)
        flag = "-version" if tool in ("ffmpeg", "ffprobe") else "--version"
        checks[tool] = inspect_version(label, lambda: command_version(path, flag) if path else None,
                                       f"Check PATH or install {label}.",
                                       minimum=(22, 19) if tool == "node" else None)

    if Path(sys.prefix).resolve() == (ROOT / ".venv").resolve():
        checks["venv"] = Check("Project .venv", sys.version.split()[0], READY, "No action needed.")
        requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")
        version = re.search(r"^edge-tts==(\S+)", requirements, re.MULTILINE)
        if not version:
            raise ValueError("Missing edge-tts version in requirements.txt")
        checks["edge_tts"] = inspect_version("EdgeTTS", edge_version,
                                             "Install requirements.txt in .venv.", expected=version.group(1))
    else:
        status = ATTENTION if (ROOT / ".venv").exists() else MISSING
        checks["venv"] = Check("Project .venv", "—", status, "Create or use .venv and rerun this check.")
        checks["edge_tts"] = Check("EdgeTTS", "—", UNKNOWN, "Run this check with .venv Python.")

    dependencies = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["dependencies"]
    for package, label in (("hyperframes", "Hyperframes"), ("@github/copilot-sdk", "Copilot SDK"), ("gsap", "GSAP")):
        checks[package] = inspect_version(label, lambda: npm_version(package),
                                          "Review npm ci.", expected=dependencies[package])
    binary = "hyperframes.cmd" if os.name == "nt" else "hyperframes"
    if checks["hyperframes"].status == READY and not os.access(ROOT / "node_modules/.bin" / binary, os.X_OK):
        checks["hyperframes"].status = ATTENTION
        checks["hyperframes"].action = "Local executable unavailable. Review npm ci."
    return checks


def speech_check(checks):
    name = "EdgeTTS connectivity"
    if any(checks[key].status != READY for key in ("edge_tts", "ffmpeg")):
        return Check(name, "—", UNKNOWN, "Check EdgeTTS and FFmpeg before testing speech.")
    try:
        import edge_tts
        from aiohttp import ClientError
        if __package__:
            from .render import VOICES, verify_audio
        else:
            from render import VOICES, verify_audio
    except ImportError:
        return Check(name, "—", ATTENTION, "Check the project Python dependencies.")
    with TemporaryDirectory() as folder:
        path = Path(folder) / "speech.mp3"
        try:
            speech = edge_tts.Communicate("The Moon orbits Earth.", VOICES["en"], rate="+15%")
            asyncio.run(asyncio.wait_for(speech.save(str(path)), timeout=20))
        except (OSError, ClientError, edge_tts.exceptions.EdgeTTSException) as error:
            return Check(name, "—", ATTENTION, f"Speech request failed ({type(error).__name__}). Check network access.")
        try:
            verify_audio(path)
        except (OSError, ValueError, subprocess.SubprocessError):
            return Check(name, "—", ATTENTION, "FFmpeg could not verify audible speech.")
    return Check(name, VOICES["en"], READY, "FFmpeg verified audible audio from EdgeTTS.")


def report(checks, speech=None, sdk=None, confirmed=()):
    access = [
        ("App sign-in", "Optional: open your profile in the Copilot App to see which account is signed in."),
        ("App model picker", "Optional: select the model name below the chat box. You don’t need to change it."),
        ("CLI sign-in", "If Copilot asks you to sign in when listing models, run copilot login in a terminal."),
    ]
    rows = list(checks.values())
    for name, action in access:
        rows.append(Check(name, "—", READY, "Confirmed by participant.") if name in confirmed
                    else Check(name, "—", UNKNOWN, action))
    sdk = sdk or Check("SDK model access", "—", UNKNOWN, "Let Copilot list the models available to write your video script, then choose one.")
    speech = speech or Check("EdgeTTS connectivity", "—", UNKNOWN, "Approve a public speech test.")
    rows.extend([sdk, speech])
    evidence = {
        "recordedAt": datetime.now(timezone.utc).isoformat(),
        "source": "Local environment check",
        "localChecks": {key: row.status == READY if row.status != UNKNOWN else None
                        for key, row in checks.items()},
        "versions": {key: row.version for key, row in checks.items() if row.version != "—"},
        "edgeTtsConnectivity": speech.status,
        "sdkModelAccess": sdk.status,
        "confirmedModel": sdk.version if sdk.status == READY else None,
    }
    assets = ROOT / "docs/assets"
    styles = (assets / "site.css").read_text(encoding="utf-8").removeprefix('@import url("./fonts.css");')
    moon = (assets / "moon.svg").read_text(encoding="utf-8")
    body = "\n".join(
        f'<tr><th scope="row">{escape(row.name)}</th><td>{escape(row.version)}</td>'
        f'<td data-status="{escape(row.status)}">{escape(row.status)}</td><td>{escape(row.action)}</td></tr>'
        for row in rows
    )
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Environment check | Lab 1</title>
<style>{styles}
.studio-grid svg{{width:100%;height:auto;max-width:300px;justify-self:center}}
.inspect-panel pre,.inspect-panel table{{font-size:14px}}
.results{{margin-top:24px;overflow:auto}}
[data-status]{{color:#ffac86}}[data-status="Ready"]{{color:var(--mint)}}
[data-status="Not checked"]{{color:var(--muted)}}
@media(max-width:1000px){{.studio-grid{{grid-template-columns:24% minmax(0,1fr);gap:16px}}}}
@media(max-width:650px){{.studio-grid{{grid-template-columns:1fr}}.studio-grid svg{{max-width:120px}}}}
</style>
<header class="nav"><div class="wrap"><span class="brand">MOONSHOT / LAB</span>
<a class="button" href="#checks">View checks ↓</a></div></header>
<main class="wrap studio"><div class="studio-heading"><div><span class="label">THIS COMPUTER</span>
<h1>01 / Environment check</h1></div></div>
<p>Review the results before approving any installation. See <a href="#checks">individual checks ↓</a> for next steps.</p>
<div class="studio-grid">{moon}<section class="inspect-panel"><h2>Recorded environment check</h2>
<pre>{escape(json.dumps(evidence, indent=2), quote=False)}</pre>
</section></div>
<section id="checks" class="inspect-panel results"><h2>Individual checks</h2>
<p>Installed packages don't confirm sign-in, model access or connectivity.</p>
<table><thead><tr><th>Requirement</th><th>Version or ID</th><th>Status</th>
<th>Suggested action</th></tr></thead><tbody>
{body}
</tbody></table></section></main></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", action="store_true", help="Write work/setup.html")
    parser.add_argument("--test-speech", action="store_true", help="Send 'The Moon orbits Earth.' to EdgeTTS and verify audio")
    args = parser.parse_args()
    results = local_checks()
    speech = speech_check(results) if args.test_speech else None
    checks = {key: row.status == READY for key, row in results.items()}
    checks["node>=22.19"] = checks["node"]
    checks["node"] = results["node"].status != MISSING
    print(json.dumps(checks, indent=2))
    if speech:
        print(f"{speech.name}: {speech.status}. {speech.action}")
    if args.html:
        path = ROOT / "work/setup.html"
        path.parent.mkdir(exist_ok=True)
        path.write_text(report(results, speech), encoding="utf-8")
        print("Wrote work/setup.html")
    print("App, account and SDK model access require separate checks.")
    return 0 if all(checks.values()) and (not speech or speech.status == READY) else 1


if __name__ == "__main__":
    sys.exit(main())
