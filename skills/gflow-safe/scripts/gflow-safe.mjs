#!/usr/bin/env node
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import { createInterface } from 'node:readline';
import { childEnv, redact } from './redact.mjs';
import os from 'node:os';
import path from 'node:path';

const home = os.homedir();
const dir = path.join(home, '.cache', 'gflow-safe');
const stateFile = path.join(dir, 'state.json');
const lock = path.join(dir, 'run.lock');
const windowMs = 600_000;
const cap = 10;
const cooldown = 45 * 60_000;
const args = process.argv.slice(2);
const candidates = process.env.GFLOW_BIN ? [process.env.GFLOW_BIN] : [
  path.join(home, '.local/bin/gflow-nano3'),
  ...process.env.PATH.split(path.delimiter).filter(Boolean)
    .flatMap(d => ['gflow-cli', 'gflow'].map(name => path.resolve(d, name))),
];
const bin = candidates.find(p => {
  try { fs.accessSync(p, fs.constants.X_OK); return fs.statSync(p).isFile(); }
  catch { return false; }
}) ?? null;

function readState() {
  let s;
  try { s = JSON.parse(fs.readFileSync(stateFile, 'utf8')); }
  catch (err) {
    if (err.code !== 'ENOENT') throw err;
    return { lastSubmitAt: 0, recentSubmits: [], cooldownUntil: 0 };
  }
  if (!Array.isArray(s.recentSubmits) ||
      ![s.lastSubmitAt, s.cooldownUntil, ...s.recentSubmits].every(t => Number.isSafeInteger(t) && t >= 0))
    throw new Error('Invalid gflow-safe state. Check ' + stateFile);
  s.recentSubmits = s.recentSubmits.filter(t => t >= Date.now() - windowMs).sort((a,b) => a-b);
  return s;
}

function save(s) {
  const tmp = stateFile + '.' + process.pid;
  fs.writeFileSync(tmp, JSON.stringify(s), { mode: 0o600 });
  fs.renameSync(tmp, stateFile);
}

function acquire() {
  // Publish a complete PID record atomically. Serialize stale lock recovery.
  const tmp = lock + '.' + process.pid;
  fs.writeFileSync(tmp, JSON.stringify({ pid: process.pid, startedAt: Date.now() }));
  try {
    try { fs.linkSync(tmp, lock); return true; }
    catch (err) { if (err.code !== 'EEXIST') throw err; }
    const guard = lock + '.recovery';
    try { fs.mkdirSync(guard); }
    catch (err) { if (err.code === 'EEXIST') return false; throw err; }
    try {
      if (fs.existsSync(lock)) {
        const { pid } = JSON.parse(fs.readFileSync(lock, 'utf8'));
        if (!Number.isSafeInteger(pid) || pid <= 0) throw new Error('Invalid PID in ' + lock);
        try { process.kill(pid, 0); return false; }
        catch (err) { if (err.code !== 'ESRCH') throw err; }
        fs.unlinkSync(lock);
      }
      fs.linkSync(tmp, lock);
      return true;
    } catch (err) {
      if (['EEXIST', 'ENOENT'].includes(err.code)) return false;
      throw err;
    } finally { fs.rmdirSync(guard); }
  } finally { fs.unlinkSync(tmp); }
}

async function run() {
  const s = readState();
  if (s.cooldownUntil > Date.now()) {
    console.error('Flow cooldown until', new Date(s.cooldownUntil).toISOString());
    return 10;
  }
  const recent = s.recentSubmits;
  const burst = recent.length >= cap ? recent[recent.length - cap] + windowMs + 5000 : 0;
  const wait = Math.max(burst, s.lastSubmitAt + 45000 + Math.random() * 15000) - Date.now();
  if (wait > 0) {
    console.error('Flow pacing delay (seconds)', Math.ceil(wait / 1000));
    await new Promise(resolve => setTimeout(resolve, wait));
  }

  // Reserve before spawning so an interrupted request still counts.
  s.lastSubmitAt = Date.now();
  recent.push(s.lastSubmitAt);
  save(s);
  const env = { ...childEnv(process.env), GFLOW_CLI_UPDATE_CHECK: '0', GFLOW_CLI_TELEMETRY: '0' };
  env.GFLOW_CLI_BROWSER_PROXY = env.GFLOW_SAFE_PROXY ?? env.GFLOW_CLI_BROWSER_PROXY ?? 'http://127.0.0.1:10808';
  const child = spawn(bin, args, { env, stdio: ['inherit', 'pipe', 'pipe'] });
  let limited = false;
  for (const [input, output] of [[child.stdout, process.stdout], [child.stderr, process.stderr]]) {
    createInterface({ input, crlfDelay: Infinity }).on('line', message => {
      if (!limited && /HTTP(?:\/\d(?:\.\d)?)?\s+403\b|PUBLIC_ERROR_UNUSUAL_ACTIVITY|WafRejectionError/i.test(message)) {
        limited = true;
        s.cooldownUntil = Date.now() + cooldown;
        save(s);
      }
      output.write(redact(message) + '\n');
    });
  }
  const code = await new Promise(resolve => {
    child.on('error', err => console.error('Flow CLI failed to start', err.code));
    child.once('close', status => resolve(status ?? 1));
  });
  s.lastSubmitAt = Date.now();
  recent[recent.length - 1] = s.lastSubmitAt;
  if (limited || code === 10) {
    s.cooldownUntil = s.lastSubmitAt + cooldown;
    console.error('Flow submissions paused for 45 minutes.');
  }
  save(s);
  return limited ? 10 : code;
}

if (!args.length || args[0] === '--status') {
  const s = readState();
  console.log(JSON.stringify({ bin, stateFile, lockPresent: fs.existsSync(lock),
    cooldownRemainingMin: Math.max(0, Math.ceil((s.cooldownUntil - Date.now()) / 60000)),
    submitsInLast10Min: s.recentSubmits.length, maxPer10Min: cap,
    secondsSinceLastSubmit: s.lastSubmitAt ? Math.floor((Date.now()-s.lastSubmitAt)/1000) : 'never'
  }, null, 2));
} else if (!bin) {
  console.error('Set GFLOW_BIN to an executable Flow CLI path.');
  process.exitCode = 127;
} else {
  fs.mkdirSync(dir, { recursive: true });
  if (!acquire()) {
    console.error('Flow lock busy', lock);
    process.exitCode = 2;
  } else {
    try { process.exitCode = await run(); }
    finally { fs.unlinkSync(lock); }
  }
}
