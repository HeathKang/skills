// Process complete text lines so a value split across stream chunks stays private.
const field = /(?:^|[_-])(?:authorization|cookie|token|access[_-]?token|refresh[_-]?token|api[_-]?(?:key|token)|password|passwd|secret|client[_-]?secret|secret[_-]?(?:access[_-]?)?key|signature|private[_-]?key)$/i;

export function childEnv(source) {
  const env = {};
  for (const [key, value] of Object.entries(source)) {
    if (!field.test(key) || key.startsWith('GFLOW_')) env[key] = value;
  }
  return env;
}

function scrub(text) {
  return text
    .replace(/(\b[\w+.-]+:\/\/)[^/\s@]+@/gi, '$1[redacted]@')
    .replace(/(\b(?:Bearer|Basic)\s+)[\w.+~\/=-]+/gi, '$1[redacted]')
    .replace(/(\b(?:set-cookie|cookie|authorization)["']?\s*[:=]\s*).*/gi, '$1[redacted]')
    .replace(/(\b[\w-]*(?:token|api[_-]?key|password|passwd|secret|secret[_-]?(?:access[_-]?)?key|signature)["']?\s*[:=]\s*)(?:"[^"]*"|'[^']*'|[^\s&,}]+)/gi, '$1[redacted]')
    .replace(/\b(?:gh[pousr]_|github_pat_|sk-|ya29\.|AIza|xox[baprs]-)[\w.-]{12,}/g, '[redacted]');
}

export function redact(line) {
  try {
    return JSON.stringify(JSON.parse(line), (key, value) => {
      if (field.test(key)) return '[redacted]';
      return typeof value === 'string' ? scrub(value) : value;
    });
  } catch {
    // A single property of pretty-printed JSON may span a complete line.
    const property = line.match(/^(\s*)"([^"]+)"\s*:\s*("(?:[^"\\]|\\.)*")(,?)\s*$/);
    if (property) {
      const [, indent, key, raw, comma] = property;
      const value = field.test(key) ? '[redacted]' : scrub(JSON.parse(raw));
      return indent + JSON.stringify(key) + ': ' + JSON.stringify(value) + comma;
    }
    return scrub(line);
  }
}
