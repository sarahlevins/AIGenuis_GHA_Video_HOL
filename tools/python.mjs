import { existsSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { resolve } from "node:path";

const python = resolve(process.platform === "win32" ? ".venv/Scripts/python.exe" : ".venv/bin/python");
if (!existsSync(python)) {
  console.error("Project .venv is missing. Follow Lab 01 to create it and install requirements.txt.");
  process.exitCode = 1;
} else {
  const child = spawnSync(python, process.argv.slice(2), { stdio: "inherit" });
  if (child.error) console.error(child.error.message);
  process.exitCode = child.status ?? 1;
}
