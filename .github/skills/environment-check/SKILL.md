---
name: environment-check
description: Run Lab 1 of the video workshop. Check this computer, show a local HTML setup report, offer approved fixes and confirm an available Copilot SDK model.
---

# Environment check

## Check the checkout and computer

1. Ask the participant to review the repository source, `.github/github-app.yml` and this skill before deciding whether to trust the project in GitHub Copilot App. Never grant trust or request blanket permission. If trust is declined, stop and offer observation mode.
2. Work from the repository root. Explain that the first pass runs local version checks and writes only `work/setup.html`. Do not install, download, sign in or call online services during this pass. Never ask for tokens, display credentials or include private paths in the report.
3. Identify the OS. Use `command -v` on macOS/Linux or `Get-Command` on Windows to check Git, Python (`python3`, `python` or `py -3`), Node.js, npm, Copilot CLI, FFmpeg and ffprobe independently. Skip Windows Store aliases and decline installer prompts. Check for `.venv/bin/python` or `.venv\Scripts\python.exe`. Do not use `npm run doctor` to bootstrap: it requires Node.js, npm and `.venv`.
4. Prefer the project interpreter, otherwise use a working Python 3.11+ interpreter: `python3 engine/doctor.py --html` (substitute the detected interpreter). Exit 1 means a local check needs attention. Confirm the file was refreshed, even on failure. If the interpreter or report fails, use the fallback below.

### Fallback without Python or Node.js

Use the App's file editor to **write** `work/setup.html` from current observations. Follow the layout in `engine/doctor.py` with the local Moon illustration, a timestamped JSON summary and a table: Requirement, Detected version, Status, Suggested action. Escape text, omit raw logs and use no scripts or external resources. Never reuse recorded example results.

- Check available executables with `--version` (`-version` for FFmpeg and ffprobe). Require Python 3.11+ and Node.js 22.19+. Check Chrome or Chromium via PATH, macOS application metadata or Windows application file properties.
- Check `.venv` and its EdgeTTS distribution metadata, `node_modules/hyperframes/package.json`, the local Hyperframes executable and `node_modules/@github/copilot-sdk/package.json`. Compare versions with `requirements.txt` and `package.json`. Do not use `npx` to probe packages.
- Give each item a row. Use **Ready** for verified versions, **Missing** for confirmed absences, **Needs attention** for failures or unsupported versions and **Not checked** when blocked. Use `—` for unknown versions. Add separate **Not checked** rows for App sign-in, App model picker, CLI sign-in, SDK model access and EdgeTTS connectivity.

## Show results before making changes

1. Open the actual `work/setup.html` in the App browser canvas using its absolute `file://` URL. Show the recorded environment check and individual checks, not just a chat summary. If the viewer can't open local files, link the file and ask the participant to open it locally and confirm review before continuing. Do not publish it or serve the repository.
2. Ask in chat which missing items or fixes to approve, including the option to skip. Show exact commands, sources, expected changes and downloads first. Wait for item-specific approval. For system tools, propose the appropriate approved OS installer or package manager. Do not install models or the Lab 5 components.
3. Offer the following project steps separately. Verify `.npmrc` uses `https://packagefeedproxy.microsoft.io/npm/` and `requirements.txt` uses `https://packagefeedproxy.microsoft.io/pypi/simple`. Explain that the lockfile references Microsoft's npm feed and `npm ci` replaces `node_modules` and can run install scripts. Stop on unavailable or overridden sources; never switch to public registries.
   - Node packages: `npm ci`.
   - Missing virtual environment: `python3 -m venv .venv` (Windows: `py -3 -m venv .venv`). Do not overwrite a broken environment without permission.
   - Python packages: `.venv/bin/python -m pip install -r requirements.txt` (Windows: `.venv\Scripts\python.exe -m pip install -r requirements.txt`).
4. Run only approved steps. Rerun the checks with the project interpreter when available, refresh the viewer and report remaining blockers. If a command fails, explain the error without exposing credentials.

## Confirm access and model choice

1. Ask the participant to confirm App sign-in and inspect the App model picker separately. Have them check CLI sign-in through its own account controls. Use browser authorization if needed. Neither an installed CLI nor an App model proves SDK access.
2. Keep the same checkout for later sessions. Do not reinstall working dependencies or add workshop extensions during setup.
3. Offer a separate EdgeTTS test. Ask before sending “The Moon orbits Earth.” to the speech service. If approved, run `engine/doctor.py --html --test-speech` with the project Python interpreter, then refresh the viewer. This regenerates the report, verifies the audio with FFmpeg and deletes the test clip. Leave connectivity **Not checked** if skipped. Ask before sending private material.
4. Explain that `node engine/director.mjs --list` contacts Copilot using CLI authentication. Ask before running it. Later drafts send storyboard text and can consume plan allowance.
5. Read the returned SDK IDs and names. If `gemini-4-neon` is listed, ask the participant to confirm it or choose another listed ID. Otherwise show the actual returned choices and ask which to use. If the call fails, the list is empty or permission is declined, report the blocker, do not invent choices or treat an old selection as verified, and stop before drafting.
6. Only after confirmation, use the file editor to write the exact listed ID alone on one line in `work/model.txt` (plain UTF-8, no quotes or JSON). Read it back and verify it matches. For every later director draft or revision, read this file as data and pass the ID as a single `--model` argument. Never execute file contents. If access changes, repeat selection.
7. Update the access rows in `work/setup.html` with the actual results and confirmed SDK ID, including partial results if blocked. Refresh the viewer. Report the tools and files used. Anyone still blocked at minute 10 can observe the presenter and use labelled examples.
