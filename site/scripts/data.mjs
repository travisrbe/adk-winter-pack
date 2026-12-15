// Regenerate the interactive drawings and src/data/pack.json from ../design, with the repo's Python venv if present.
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const venv = path.join(root, ".venv", process.platform === "win32" ? "Scripts/python.exe" : "bin/python");
const py = existsSync(venv) ? venv : process.platform === "win32" ? "py" : "python3";
const r = spawnSync(py, [path.join(root, "tools", "build_data.py")], { stdio: "inherit" });
process.exit(r.status ?? 1);
