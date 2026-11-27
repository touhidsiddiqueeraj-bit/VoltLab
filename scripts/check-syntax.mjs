// scripts/check-syntax.mjs — dependency-free JS/ESM syntax check across the repo.
// Used both locally (`npm run check:syntax`) and in GitHub Actions CI/CD.

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const TARGETS = ['server.js', 'app', 'sim', 'mcp', 'electron', 'docs/demo', 'scripts', 'test'];

function collectFiles(entry) {
  const full = path.join(ROOT, entry);
  if (!fs.existsSync(full)) return [];
  const stat = fs.statSync(full);
  if (stat.isFile()) return /\.(?:m?js)$/.test(full) ? [full] : [];
  if (!stat.isDirectory()) return [];
  const out = [];
  for (const name of fs.readdirSync(full).sort()) {
    out.push(...collectFiles(path.join(entry, name)));
  }
  return out;
}

const files = TARGETS.flatMap(collectFiles);
for (const file of files) {
  execFileSync(process.execPath, ['--check', file], { stdio: 'inherit' });
}
console.log(`Syntax OK (${files.length} JS/MJS files)`);
