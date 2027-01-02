#!/usr/bin/env node
/**
 * Build offline boundary-aware multilingual routing index for Jev unified skill router.
 *
 * Strictly read-only against `.agent-skills/skills.json` and `SKILL.md`/`SKILL.toon`.
 * Outputs derived artifacts to `~/.agents/jev/routing-index.v1.json` + `.f32` (or --out-dir).
 *
 * Features (100% data-driven, zero hardcoded skill names or glossaries):
 *  - Boundary-aware split: separates positive triggers from negative/route-out clauses
 *    ("Do not use...", "Not for...", "Route X to `skill`...", "use `skill` instead").
 *  - Extracts validated redirect edges from negative clauses and preserves typed relationship modes.
 *  - Computes uniform positive docs (name + taxonomy + positiveText + tags + triggers + toonHint)
 *    for ALL canonical and materialized expanded skills.
 *  - Computes corpus-level IDF, avgDocLen, auto-derived `anchorTerms`, CSLS `hubScore`,
 *    taxonomy `categoryCentroids`, and generic structural `capabilities`.
 */

import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, realpathSync, renameSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = resolve(HERE, '..');
const DEFAULT_CATALOG = resolve(REPO_ROOT, '.agent-skills', 'skills.json');
const DEFAULT_OUT_DIR = join(homedir(), '.agents', 'jev');
const DEFAULT_EMBED_URL = process.env.JEV_EMBED_ENDPOINT || 'http://127.0.0.1:18018/v1/embeddings';
const DEFAULT_EMBED_MODEL = process.env.JEV_EMBED_MODEL || 'bge-m3-Q8_0';

const GENERIC_NON_ANCHOR_TOKENS = new Set([
  'the', 'and', 'for', 'with', 'from', 'into', 'that', 'this', 'use', 'using', 'used',
  'when', 'where', 'what', 'which', 'how', 'why', 'not', 'but', 'all', 'any', 'can',
  'will', 'are', 'was', 'were', 'your', 'our', 'their', 'its', 'just', 'like', 'also',
  'only', 'very', 'more', 'most', 'some', 'such', 'about', 'after', 'before', 'over',
  'under', 'help', 'work', 'task', 'skill', 'skills', 'tool', 'tools', 'system', 'file',
  'files', 'code', 'data', 'make', 'build', 'create', 'run', 'check', 'mode', 'best',
  'other', 'general', 'project', 'projects', 'support', 'based',
]);

const NEGATIVE_SENTENCE_RE = new RegExp(
  [
    '\\b(?:do not use|don\'t use|never use|not for|not meant for|is not an?|avoid using|skip when|outside scope)\\b',
    '(?:^|[;:])\\s*(?:route|redirect|defer|hand off|delegate)\\b[^.]*\\bto\\b',
    '\\broute\\s+[^.;]{3,120}\\bto\\s+`?[a-z0-9][a-z0-9-]+`?',
    '\\buse\\s+`?[a-z0-9][a-z0-9-]+`?\\s+instead\\b',
    '\\binstead of\\s+(?:using\\s+)?(?:`[a-z0-9][a-z0-9-]+`|[a-z0-9]+-[a-z0-9-]+)',
  ].join('|'),
  'i'
);

// Matches opening routing boilerplate like "Route observability work from the current packet into one monitoring brief."
// which IS a positive description, NOT a route-out negation!
const POSITIVE_SELF_ROUTE_RE = /^route\s+[^.]*\binto\s+(?:one|a|either|the)\b/i;

function splitSentences(text) {
  if (!text) return [];
  const raw = String(text).replace(/\s+/g, ' ').trim();
  const parts = [];
  let buf = '';
  let depth = 0;
  for (let i = 0; i < raw.length; i++) {
    const ch = raw[i];
    if (ch === '(' || ch === '[') depth++;
    else if ((ch === ')' || ch === ']') && depth > 0) depth--;
    buf += ch;
    if (depth === 0 && (ch === '.' || ch === ';' || ch === '!' || ch === '?')) {
      const next = raw[i + 1] || '';
      const prev = raw[i - 1] || '';
      const isDecimalOrExt = ch === '.' && ((/[0-9]/.test(prev) && /[0-9]/.test(next)) || /(?:\.js|\.ts|\.py|\.md|\.json|\.env|v\d)$/i.test(buf));
      if (!isDecimalOrExt && (!next || /\s/.test(next))) {
        parts.push(buf.trim());
        buf = '';
      }
    }
  }
  if (buf.trim()) parts.push(buf.trim());
  return parts;
}

function extractSkillMentions(text, validSkillSet, selfName) {
  const found = new Set();
  for (const m of text.matchAll(/`([a-z0-9][a-z0-9-]+)`|\b([a-z0-9]+(?:-[a-z0-9]+)+)\b/gi)) {
    const candidate = (m[1] || m[2] || '').toLowerCase();
    if (candidate && candidate !== selfName && validSkillSet.has(candidate)) {
      found.add(candidate);
    }
  }
  return [...found];
}

export function splitBoundaryDescription(description, selfName, validSkillSet) {
  const sentences = splitSentences(description);
  const pos = [];
  const neg = [];
  const redirects = [];

  for (const s of sentences) {
    const parenNegMatch = s.match(/\(([^)]*(?:only|not for|do not use|instead|use\s+[a-z0-9-]+)[^)]*)\)/i);
    if (POSITIVE_SELF_ROUTE_RE.test(s)) {
      pos.push(s);
      continue;
    }
    if (NEGATIVE_SENTENCE_RE.test(s)) {
      neg.push(s);
      const targets = extractSkillMentions(s, validSkillSet, selfName);
      if (targets.length) redirects.push({ clause: s, targets });
      continue;
    }
    if (parenNegMatch && /\b(for\s+[^)]*\buse\b|not for|do not use|instead)\b/i.test(parenNegMatch[1])) {
      const cleaned = s.replace(parenNegMatch[0], '').replace(/\s+/g, ' ').trim();
      if (cleaned) pos.push(cleaned);
      neg.push(parenNegMatch[1].trim());
      const targets = extractSkillMentions(parenNegMatch[1], validSkillSet, selfName);
      if (targets.length) redirects.push({ clause: parenNegMatch[1].trim(), targets });
      continue;
    }
    // Handle trailing inline negation like ", not an already-open tab..." or "; not for ..."
    const inlineNegMatch = s.match(/([,;]\s*(?:not\s+(?:an?|for|when|general|generic|broad)\b.*))$/i);
    if (inlineNegMatch && inlineNegMatch.index > 30) {
      const cleaned = s.slice(0, inlineNegMatch.index).trim();
      const negPart = inlineNegMatch[1].replace(/^[,;\s]+/, '').trim();
      if (cleaned) pos.push(cleaned);
      if (negPart) {
        neg.push(negPart);
        const targets = extractSkillMentions(negPart, validSkillSet, selfName);
        if (targets.length) redirects.push({ clause: negPart, targets });
      }
      continue;
    }
    pos.push(s);
  }

  const positiveText = (pos.length ? pos : sentences.slice(0, 1)).join(' ').trim();
  const negativeText = neg.join(' ').trim();
  return { positiveText, negativeText, redirects };
}

const READ_ONLY_CAPABILITY_RE = /\b(?:read[-\s]?only|read\/convert\s+only|read\/diff\/convert\s+only|parse[-\s]?only|do not use for (?:binary )?editing|for (?:binary )?editing[^.;]{0,50}\buse\b)/i;
const PAID_CLOUD_CAPABILITY_RE = /\b(?:paid\s+cloud|commercial\s+api|hosted\s+saas|subscription\s+required|requires?\s+a?\s*paid\s+(?:account|api|subscription)|api\s+key\s+required\s+to\s+bill)\b/i;

function deriveCapabilities(description, positiveText) {
  const fullDesc = String(description || '');
  const posText = String(positiveText || '');
  const readOnly = READ_ONLY_CAPABILITY_RE.test(fullDesc);
  const paidCloud = PAID_CLOUD_CAPABILITY_RE.test(fullDesc)
    && !/\b(?:open[- ]?source|self[- ]?hosted|local)\b/i.test(posText);
  return { readOnly, paidCloud };
}

export function tokenizeIndexText(text) {
  const lower = String(text || '').toLowerCase();
  const raw = lower.match(/[a-z0-9][a-z0-9.+#/-]*|[가-힣]+/g) || [];
  const out = [];
  for (const tok of raw) {
    if (/^\d+$/.test(tok)) continue;
    if (/^[가-힣]+$/.test(tok)) {
      if (tok.length >= 2) {
        out.push(tok);
        if (tok.length >= 3) {
          const stem = tok.replace(/(?:에서|으로|이랑|까지|부터|하고|해서|처럼|보다|은|는|이|가|을|를|도|만|와|과|랑|로|에|의)$/, '');
          if (stem.length >= 2 && stem !== tok) out.push(stem);
        }
      }
      continue;
    }
    if (tok.length >= 2) out.push(tok);
    if (/[/-]/.test(tok)) {
      for (const part of tok.split(/[/-]+/)) {
        if (part.length >= 2) out.push(part);
      }
    }
  }
  return out;
}

export function computeCorpusStatsAndAnchors(entries) {
  const docCount = entries.length || 1;
  const df = new Map();
  let totalDocLen = 0;

  for (const e of entries) {
    const posFields = [
      e.name || '',
      e.category || '',
      e.subcategory || '',
      ...(Array.isArray(e.tags) ? e.tags : []),
      ...(Array.isArray(e.triggers) ? e.triggers : []),
      e.positiveText || '',
      e.toonHint || '',
    ].join(' ');
    const toks = tokenizeIndexText(posFields);
    totalDocLen += toks.length;
    const seen = new Set(toks);
    for (const t of seen) {
      df.set(t, (df.get(t) || 0) + 1);
    }
  }

  const avgDocLen = Number((totalDocLen / docCount).toFixed(2)) || 1;
  const idf = {};
  for (const [term, count] of df.entries()) {
    idf[term] = Number(Math.log(1 + (docCount - count + 0.5) / (count + 0.5)).toFixed(4));
  }

  const maxAnchorDf = Math.max(8, Math.floor(0.10 * docCount));
  const anchorSet = new Set();
  for (const e of entries) {
    const structStr = [
      e.name || '',
      e.category || '',
      e.subcategory || '',
      ...(Array.isArray(e.tags) ? e.tags : []),
      ...(Array.isArray(e.triggers) ? e.triggers : []),
    ].join(' ');
    for (const tok of tokenizeIndexText(structStr)) {
      if (GENERIC_NON_ANCHOR_TOKENS.has(tok)) continue;
      if ((df.get(tok) || 0) <= maxAnchorDf) anchorSet.add(tok);
    }
  }

  const medianIdf = Number(
    Math.min(3.8, Math.max(1.8, Math.log(1 + docCount / Math.max(2, docCount * 0.03)))).toFixed(4),
  );

  return {
    bm25: { docCount, avgDocLen, medianIdf, idf },
    anchorTerms: [...anchorSet].sort(),
  };
}

function readToonTriggers(skillPath, sourcePath = null, catalogDir = join(REPO_ROOT, '.agent-skills'), sharedSkillsRoot = join(homedir(), '.agents', 'skills')) {
  for (const rel of [skillPath, sourcePath]) {
    if (!rel) continue;
    const toonRel = String(rel).replace(/\/SKILL\.md$/, '/SKILL.toon');
    for (const baseDir of [catalogDir, sharedSkillsRoot]) {
      try {
        const toonPath = join(baseDir, toonRel);
        if (!existsSync(toonPath)) continue;
        const txt = readFileSync(toonPath, 'utf8');
        const collected = [];
        let inU = false;
        for (const rawLine of txt.split('\n')) {
          const trimmed = rawLine.trim();
          if (/^U\[\d+\]:/i.test(trimmed)) { inU = true; continue; }
          if (inU) {
            if (/^[A-Z](?:\[\d+\])?[:{]/.test(trimmed)) {
              inU = false;
            } else if (trimmed && !/^(?:not for|do not use|don't use|never use|route\b.*\bto\b|avoid using)\b/i.test(trimmed)) {
              collected.push(trimmed);
              if (collected.length >= 6) break;
              continue;
            } else {
              continue;
            }
          }
          if (/^(?:G:|T:|W:|U:|triggers?:|when:)/i.test(trimmed)) {
            collected.push(trimmed.replace(/^[A-Za-z]+:\s*/, ''));
          }
        }
        const cleaned = collected.join(' ').replace(/\s+/g, ' ').trim().slice(0, 240);
        if (cleaned) return cleaned;
      } catch {
        /* continue */
      }
    }
  }
  return '';
}

function computeHubScoresAndCentroids(entries, posVecs, dim) {
  const n = entries.length;
  if (!n || dim <= 0 || posVecs.length !== n) {
    return { globalMeanHub: 0, categoryCentroids: {} };
  }
  const k = Math.min(15, Math.max(1, n - 1));
  let hubSum = 0;
  const catSums = new Map();
  const catCounts = new Map();

  for (let i = 0; i < n; i++) {
    const vi = posVecs[i];
    const cat = entries[i].category || '';
    if (cat) {
      let acc = catSums.get(cat);
      if (!acc) {
        acc = new Float64Array(dim);
        catSums.set(cat, acc);
        catCounts.set(cat, 0);
      }
      for (let d = 0; d < dim; d++) acc[d] += vi[d];
      catCounts.set(cat, catCounts.get(cat) + 1);
    }

    if (n <= 1) {
      entries[i].hubScore = 0;
      continue;
    }
    const sims = [];
    for (let j = 0; j < n; j++) {
      if (i === j) continue;
      const vj = posVecs[j];
      let dot = 0;
      for (let d = 0; d < dim; d++) dot += vi[d] * vj[d];
      sims.push(dot);
    }
    sims.sort((a, b) => b - a);
    let topSum = 0;
    for (let m = 0; m < k; m++) topSum += sims[m];
    const hub = Number((topSum / k).toFixed(5));
    entries[i].hubScore = hub;
    hubSum += hub;
  }

  const categoryCentroids = {};
  for (const [cat, acc] of catSums.entries()) {
    let norm = 0;
    for (let d = 0; d < dim; d++) norm += acc[d] * acc[d];
    norm = Math.sqrt(norm) || 1;
    const centroid = new Array(dim);
    for (let d = 0; d < dim; d++) centroid[d] = Number((acc[d] / norm).toFixed(5));
    categoryCentroids[cat] = centroid;
  }

  return {
    globalMeanHub: Number((hubSum / n).toFixed(5)),
    categoryCentroids,
  };
}

async function embedBatch(endpoint, model, texts) {
  const res = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ model, input: texts }),
  });
  if (!res.ok) {
    const errText = await res.text().catch(() => '');
    throw new Error(`Embedding server error ${res.status}: ${errText.slice(0, 200)}`);
  }
  const payload = await res.json();
  const rows = (payload.data || []).sort((a, b) => a.index - b.index);
  return rows.map(r => {
    const vec = Float32Array.from(r.embedding);
    let norm = 0;
    for (let i = 0; i < vec.length; i++) norm += vec[i] * vec[i];
    norm = Math.sqrt(norm) || 1;
    for (let i = 0; i < vec.length; i++) vec[i] /= norm;
    return vec;
  });
}

function parseCliArgs(argv) {
  const opts = {
    catalog: DEFAULT_CATALOG,
    outDir: DEFAULT_OUT_DIR,
    embedUrl: DEFAULT_EMBED_URL,
    embedModel: DEFAULT_EMBED_MODEL,
    batchSize: 16,
    concurrency: 4,
    skipEmbed: false,
    includeExpanded: null,
    includeLocalSkills: false,
    forceFullEmbed: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--catalog') opts.catalog = resolve(argv[++i]);
    else if (a === '--out-dir') opts.outDir = resolve(argv[++i]);
    else if (a === '--embed-url') opts.embedUrl = argv[++i];
    else if (a === '--embed-model') opts.embedModel = argv[++i];
    else if (a === '--batch-size') opts.batchSize = Number(argv[++i]) || 16;
    else if (a === '--concurrency') opts.concurrency = Math.max(1, Math.min(8, Number(argv[++i]) || 4));
    else if (a === '--skip-embed') opts.skipEmbed = true;
    else if (a === '--include-expanded') opts.includeExpanded = true;
    else if (a === '--no-expanded') opts.includeExpanded = false;
    else if (a === '--include-local-skills') opts.includeLocalSkills = true;
    else if (a === '--force-full-embed') opts.forceFullEmbed = true;
  }
  return opts;
}

function sha256Text(text) {
  return createHash('sha256').update(String(text || '')).digest('hex').slice(0, 24);
}

function readLocalSkillEntry(skillDir, name) {
  const mdPath = join(skillDir, 'SKILL.md');
  const raw = readFileSync(mdPath, 'utf8');
  if (!raw.startsWith('---')) return null;
  const end = raw.indexOf('\n---', 3);
  if (end <= 0) return null;
  const fm = raw.slice(3, end);
  let desc = '';
  const lines = fm.split('\n');
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^description:\s*(.*)$/);
    if (!m) continue;
    const v = m[1].trim();
    if (v === '>' || v === '|-' || v === '>-' || v === '|') {
      const parts = [];
      for (let j = i + 1; j < lines.length && /^[ \t]+/.test(lines[j]); j++) parts.push(lines[j].trim());
      desc = parts.join(' ').trim();
    } else {
      desc = v.replace(/^['"]|['"]$/g, '').trim();
    }
    break;
  }
  if (!desc || desc.length < 15) return null;
  return {
    name,
    category: 'local',
    subcategory: 'installed',
    path: `${name}/SKILL.md`,
    tags: ['local-skill', ...name.split('-').filter(t => t.length >= 2).slice(0, 5)],
    description: desc,
    local: true,
  };
}

async function embedDocsWithPool(endpoint, model, texts, batchSize, concurrency) {
  const results = new Array(texts.length);
  const chunks = [];
  for (let i = 0; i < texts.length; i += batchSize) {
    chunks.push({ start: i, items: texts.slice(i, i + batchSize) });
  }
  let cursor = 0;
  async function worker() {
    while (cursor < chunks.length) {
      const idx = cursor++;
      const chunk = chunks[idx];
      const vecs = await embedBatch(endpoint, model, chunk.items);
      for (let j = 0; j < vecs.length; j++) results[chunk.start + j] = vecs[j];
    }
  }
  const workers = Array.from({ length: Math.min(concurrency, chunks.length) }, () => worker());
  await Promise.all(workers);
  return results;
}

async function main() {
  const t0 = performance.now();
  const opts = parseCliArgs(process.argv.slice(2));
  const rawCatalog = readFileSync(opts.catalog, 'utf8');
  const catalogSha256 = createHash('sha256').update(rawCatalog).digest('hex');
  const catalog = JSON.parse(rawCatalog);
  const sharedSkillsRoot = join(homedir(), '.agents', 'skills');
  const baseSkills = [...(catalog.skills || [])];
  const seenNames = new Set(baseSkills.map(s => s.name));
  if (opts.includeExpanded !== false && Array.isArray(catalog.expanded_skills)) {
    for (const exp of catalog.expanded_skills) {
      if (!exp || typeof exp.name !== 'string' || seenNames.has(exp.name)) continue;
      if (opts.includeExpanded === true || existsSync(join(sharedSkillsRoot, `${exp.name}/SKILL.md`))) {
        seenNames.add(exp.name);
        baseSkills.push({ ...exp, expanded: true });
      }
    }
  }
  if (opts.includeLocalSkills && existsSync(sharedSkillsRoot)) {
    try {
      for (const dent of readdirSync(sharedSkillsRoot, { withFileTypes: true })) {
        if (!dent.isDirectory() || dent.name.startsWith('.') || seenNames.has(dent.name)) continue;
        const localMd = join(sharedSkillsRoot, dent.name, 'SKILL.md');
        if (!existsSync(localMd)) continue;
        const entry = readLocalSkillEntry(join(sharedSkillsRoot, dent.name), dent.name);
        if (entry) {
          seenNames.add(dent.name);
          baseSkills.push(entry);
        }
      }
    } catch { /* ignore unreadable shared root */ }
  }
  const skills = baseSkills;
  const validSkillSet = new Set(skills.map(s => s.name));

  const entries = [];
  const posDocs = [];
  const negJobs = [];

  const catalogDir = dirname(opts.catalog);
  for (let i = 0; i < skills.length; i++) {
    const s = skills[i];
    const { positiveText, negativeText, redirects } = splitBoundaryDescription(s.description || '', s.name, validSkillSet);
    const toonHint = readToonTriggers(s.path || `${s.name}/SKILL.md`, s.source_path || null, catalogDir, sharedSkillsRoot);
    const tags = Array.isArray(s.tags) ? s.tags : [];
    const triggers = Array.isArray(s.triggers) ? s.triggers : [];
    const capabilities = deriveCapabilities(s.description || '', positiveText);

    // Uniform positive document for dense embedding across ALL canonical + expanded skills
    const posDoc = [
      `${s.name} (${s.category || ''}/${s.subcategory || ''})`,
      positiveText,
      triggers.length ? `Triggers: ${triggers.join(', ')}` : '',
      tags.length ? `Tags: ${tags.join(', ')}` : '',
      toonHint,
    ].filter(Boolean).join('. ');

    const posDocSha256 = sha256Text(posDoc);
    posDocs.push(posDoc);

    let negVecIndex = -1;
    let negDocSha256 = null;
    if (negativeText) {
      negVecIndex = negJobs.length;
      const negText = `${s.name} (${s.category || ''}/${s.subcategory || ''}): ${negativeText}`;
      negDocSha256 = sha256Text(negText);
      negJobs.push({ skillIndex: i, name: s.name, text: negText, sha256: negDocSha256 });
    }

    entries.push({
      name: s.name,
      category: s.category || '',
      subcategory: s.subcategory || '',
      path: String(s.path || `${s.name}/SKILL.md`).replace(/\\/g, '/'),
      ...(s.source_path ? { sourcePath: String(s.source_path).replace(/\\/g, '/') } : {}),
      ...(s.expanded ? { expanded: true } : {}),
      ...(s.local ? { local: true } : {}),
      tags,
      triggers,
      positiveText,
      negativeText,
      redirects,
      capabilities,
      toonHint,
      posDocSha256,
      ...(negDocSha256 ? { negDocSha256 } : {}),
      posVecIndex: i,
      negVecIndex,
    });
  }

  const { bm25, anchorTerms } = computeCorpusStatsAndAnchors(entries);

  let dim = 0;
  let posVecs = [];
  let negVecs = [];

  mkdirSync(opts.outDir, { recursive: true });
  const binFile = 'routing-index.v1.f32';
  const jsonFile = 'routing-index.v1.json';
  const binPath = join(opts.outDir, binFile);
  const jsonPath = join(opts.outDir, jsonFile);

  if (!opts.skipEmbed) {
    const prevPos = new Map();
    const prevNeg = new Map();
    let prevDim = 0;
    if (!opts.forceFullEmbed && existsSync(jsonPath) && existsSync(binPath)) {
      try {
        const prevMeta = JSON.parse(readFileSync(jsonPath, 'utf8'));
        if (prevMeta?.embedModel === opts.embedModel && prevMeta?.dim > 0 && Array.isArray(prevMeta?.skills)) {
          const buf = readFileSync(binPath);
          const f32 = new Float32Array(buf.buffer, buf.byteOffset, Math.floor(buf.byteLength / 4));
          prevDim = prevMeta.dim;
          const pOff = prevMeta.posOffset || 0;
          const nOff = prevMeta.negOffset || prevMeta.skills.length;
          for (const ps of prevMeta.skills) {
            if (ps?.posDocSha256 && Number.isInteger(ps.posVecIndex) && (pOff + ps.posVecIndex + 1) * prevDim <= f32.length) {
              const start = (pOff + ps.posVecIndex) * prevDim;
              prevPos.set(`${ps.name}\0${ps.posDocSha256}`, f32.slice(start, start + prevDim));
            }
            if (ps?.negDocSha256 && Number.isInteger(ps.negVecIndex) && ps.negVecIndex >= 0 && (nOff + ps.negVecIndex + 1) * prevDim <= f32.length) {
              const start = (nOff + ps.negVecIndex) * prevDim;
              prevNeg.set(`${ps.name}\0${ps.negDocSha256}`, f32.slice(start, start + prevDim));
            }
          }
        }
      } catch {
        prevPos.clear();
        prevNeg.clear();
        prevDim = 0;
      }
    }

    posVecs = new Array(posDocs.length);
    const missingPosIdx = [];
    const missingPosTexts = [];
    for (let i = 0; i < entries.length; i++) {
      const hit = prevPos.get(`${entries[i].name}\0${entries[i].posDocSha256}`);
      if (hit && prevDim > 0) {
        posVecs[i] = hit;
      } else {
        missingPosIdx.push(i);
        missingPosTexts.push(posDocs[i]);
      }
    }
    negVecs = new Array(negJobs.length);
    const missingNegIdx = [];
    const missingNegTexts = [];
    for (let i = 0; i < negJobs.length; i++) {
      const hit = prevNeg.get(`${negJobs[i].name}\0${negJobs[i].sha256}`);
      if (hit && prevDim > 0) {
        negVecs[i] = hit;
      } else {
        missingNegIdx.push(i);
        missingNegTexts.push(negJobs[i].text);
      }
    }

    const reusedPos = posDocs.length - missingPosTexts.length;
    const reusedNeg = negJobs.length - missingNegTexts.length;
    console.log(`Embedding index: reused ${reusedPos}/${posDocs.length} pos, ${reusedNeg}/${negJobs.length} neg; embedding ${missingPosTexts.length} pos, ${missingNegTexts.length} neg via ${opts.embedUrl}...`);
    if (missingPosTexts.length > 0) {
      const newPosVecs = await embedDocsWithPool(opts.embedUrl, opts.embedModel, missingPosTexts, opts.batchSize, opts.concurrency);
      for (let k = 0; k < missingPosIdx.length; k++) posVecs[missingPosIdx[k]] = newPosVecs[k];
    }
    if (missingNegTexts.length > 0) {
      const newNegVecs = await embedDocsWithPool(opts.embedUrl, opts.embedModel, missingNegTexts, opts.batchSize, opts.concurrency);
      for (let k = 0; k < missingNegIdx.length; k++) negVecs[missingNegIdx[k]] = newNegVecs[k];
    }
    dim = posVecs[0]?.length || prevDim || 0;
  }

  const { globalMeanHub, categoryCentroids } = computeHubScoresAndCentroids(entries, posVecs, dim);

  // Pack float32 binary: [all posVecs..., all negVecs...]

  if (dim > 0) {
    const totalVecs = posVecs.length + negVecs.length;
    const packed = new Float32Array(totalVecs * dim);
    let offset = 0;
    for (const v of posVecs) { packed.set(v, offset); offset += dim; }
    for (const v of negVecs) { packed.set(v, offset); offset += dim; }
    const binTmp = `${binPath}.${process.pid}.tmp`;
    writeFileSync(binTmp, Buffer.from(packed.buffer));
    renameSync(binTmp, binPath);
  }

  const indexMeta = {
    version: 2,
    builtAt: new Date().toISOString(),
    catalogPath: opts.catalog,
    catalogSha256,
    skillCount: entries.length,
    negativeCount: negJobs.length,
    redirectCount: entries.reduce((sum, e) => sum + e.redirects.length, 0),
    embedModel: opts.embedModel,
    embedEndpoint: opts.embedUrl,
    dim,
    posOffset: 0,
    negOffset: posVecs.length,
    vectorsFile: dim > 0 ? binFile : null,
    globalMeanHub,
    categoryCentroids,
    bm25,
    anchorTerms,
    relationshipGroups: catalog.relationship_groups || {},
    skills: entries,
  };

  const jsonTmp = `${jsonPath}.${process.pid}.tmp`;
  writeFileSync(jsonTmp, JSON.stringify(indexMeta, null, 2));
  renameSync(jsonTmp, jsonPath);

  const elapsedSec = ((performance.now() - t0) / 1000).toFixed(2);
  console.log(`\nBuilt offline routing index in ${elapsedSec}s:`);
  console.log(`  JSON: ${jsonPath} (${entries.length} skills, ${negJobs.length} negative boundary clauses, ${indexMeta.redirectCount} redirect edges)`);
  if (dim > 0) console.log(`  BIN:  ${binPath} (${posVecs.length + negVecs.length} x ${dim} float32)`);
}

if (process.argv[1] && realpathSync(resolve(process.argv[1])) === realpathSync(fileURLToPath(import.meta.url))) {
  main().catch(err => {
    console.error(err);
    process.exit(1);
  });
}
