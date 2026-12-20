---
name: environment-check
description: Run Lab 1 of the video workshop. Check this computer, show a local HTML setup report, offer approved fixes and confirm an available Copilot SDK model.
---

# Environment check

## Check the checkout and computer

1. Ask the participant to review the repository source, `.github/github-app.yml` and this skill before deciding whether to trust the project in GitHub Copilot App. Never grant trust or request blanket permission. If trust is declined, stop and offer observation mode.
2. Work from the repository root. Explain that the first pass checks local versions and writes `work/setup.html` and `work/setup-state.json`. No installs, downloads, sign-ins or service calls. Never ask for tokens or include private paths in the report.
3. Run `python3 .github/skills/environment-check/scripts/check.py` (Windows: `py -3 .github/skills/environment-check/scripts/check.py`). Use Python 3.11+ and skip Windows Store aliases. The script prefers the project `.venv` when present. It does not require Node.js to generate a report.
4. Open the fresh `file://` URL printed by the script even if checks failed. Exit 1 with a new URL means a check needs attention. If there is no new URL, diagnose the failure rather than showing a stale report. Use the fallback only when the script cannot run.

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
4. Run only approved steps. Rerun the offline command after changes and refresh the viewer. Running without flags resets earlier access results, not `work/model.txt`. Finish local fixes before testing services. Never reinstall working dependencies.

## Confirm access and model choice

After local checks pass, ask one question in the participant’s language. Use this wording in English:

> Your computer has the tools it needs. Can I connect to GitHub Copilot to see which models you can use to write your video script?
>
> I’ll show you the list so you can choose a model. This won’t change the model in this chat or send a video request.

Offer **Show available models** and **Skip for now**. Do not ask participants to check three accounts or settings first. Keep script names, flags and internal labels out of the question. If they skip, explain that they can follow the examples but need to choose a model before drafting.

If the list fails, explain that the workshop uses Copilot’s command-line tool separately from the App. If the error indicates a sign-in problem, ask them to open a terminal, run `copilot login` and follow the browser prompts. Ask before retrying. Do not assume every failure is a sign-in problem.

Append one option at a time to the same `check.py` command. Each action refreshes the report without repeating the other service calls. Refresh the browser canvas after each step. Do not edit the generated files by hand.

| Option | When to use it |
|---|---|
| `--confirmed app picker cli` | Optional. Only record checks the participant explicitly reports: signed in to the App, can open the model menu below the chat box, or signed in to Copilot in a terminal. Omit unconfirmed items. Do not infer them from the model list. |
| `--list-models` | Ask before contacting Copilot with CLI authentication. `models.py` calls `node engine/director.mjs --list` and returns actual IDs and names. If declined, empty or unsuccessful, report the blocker and stop before drafting. Never rely on a previous model file. |
| `--select-model ID` | Ask the participant to confirm `gemini-4-neon` if listed or choose another listed ID. If unavailable, show the returned choices. Pass the exact confirmed ID as one argument. The script validates it against the list, writes `work/model.txt` and verifies the saved text offline. |
| `--test-speech` | Ask separately before sending “The Moon orbits Earth.” to EdgeTTS. FFmpeg checks the returned audio and the temporary clip is deleted. Leave connectivity **Not checked** if skipped. Ask before sending private material. |

Report the actual results, model ID, tools and files used. Model listing does not test a draft. Later drafts may consume plan allowance. Read `work/model.txt` as data and pass its ID as one `--model` argument for every draft or revision. If access changes, repeat selection. Keep the same worktree for later sessions. Anyone still blocked at minute 10 can use the labelled examples.
