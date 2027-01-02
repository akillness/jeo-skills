/**
 * Jev Unified Skill Routing Engine (v3 — Data-Driven, Zero-Hardcoding)
 *
 * Single source of truth for skill routing across Jev harness, host plugins, and jeo-code:
 *  - Stage 0: Conversational / choice-reply abstention pre-gate (<1ms) using auto-derived catalog anchors
 *  - Stage 1: Multi-intent clause decomposition + IDF BM25 + CSLS hubness-corrected BGE-M3 dense +
 *             batched negated-phrase embedding veto + uniform all-category centroid isolation
 *  - Stage 2: Multilingual bge-reranker-v2-m3 (2A) or calibrated Stage-2B qev-0.8b verification
 *  - Stage 3: Honest calibrated abstention + score-cliff cutoff + complementary companion promotion
 */

import { existsSync, readFileSync, statSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join, resolve } from 'node:path';

export const DEFAULT_ROUTING_INDEX_PATH = process.env.JEV_ROUTING_INDEX_PATH
  || join(homedir(), '.agents', 'jev', 'routing-index.v1.json');
export const DEFAULT_EMBED_ENDPOINT = process.env.JEV_EMBED_ENDPOINT
  || 'http://127.0.0.1:18018/v1/embeddings';
export const DEFAULT_EMBED_MODEL = process.env.JEV_EMBED_MODEL || 'bge-m3-Q8_0';
export const DEFAULT_RERANK_ENDPOINT = process.env.JEV_RERANK_ENDPOINT
  || 'http://127.0.0.1:18019/v1/rerank';
export const DEFAULT_RERANK_MODEL = process.env.JEV_RERANK_MODEL || 'bge-reranker-v2-m3';

const SINGLE_CHAR_KO_TECH = new Set(['웹', '앱', '깃', '봇', '맵', '뷰', '툴']);
const COMPLEMENTARY_REL_MODES = new Set(['layered', 'companion', 'pipeline', 'requires', 'complementary']);
const GENERIC_STRUCT_STOP = new Set([
  'the', 'and', 'for', 'with', 'from', 'into', 'that', 'this', 'use', 'using', 'used',
  'system', 'setup', 'best', 'practices', 'design', 'web', 'game', 'development',
  'analysis', 'automation', 'performance', 'optimization', 'testing', 'code', 'review',
  'agent', 'skills', 'skill', 'pack', 'fundamentals', 'tools', 'tool', 'file', 'files',
  'mode', 'general', 'project', 'support', 'based', 'data', 'build', 'create', 'run',
]);

// Expanded EN + KO conversational stopwords — critically excludes confirmation tokens like "ok"
const STOPWORDS = new Set([
  'the', 'and', 'for', 'with', 'from', 'into', 'that', 'this', 'have', 'has', 'had',
  'what', 'when', 'where', 'which', 'how', 'why', 'who', 'whom', 'does', 'did', 'not',
  'but', 'all', 'any', 'can', 'could', 'would', 'should', 'will', 'shall', 'may', 'might',
  'are', 'was', 'were', 'been', 'being', 'you', 'your', 'our', 'their', 'they', 'them',
  'its', 'it', 'just', 'like', 'also', 'only', 'very', 'much', 'more', 'most', 'some',
  'such', 'then', 'than', 'about', 'after', 'before', 'over', 'under', 'here', 'there',
  'use', 'using', 'used', 'make', 'need', 'want', 'help', 'please', 'work', 'task', 'skill',
  'ok', 'okay', 'yes', 'yep', 'yeah', 'nope', 'no', 'nah', 'sure', 'fine', 'good', 'great',
  'thanks', 'thank', 'hello', 'hey', 'hi', 'bye', 'proceed', 'continue', 'ahead', 'looks',
  'sounds', 'option', 'choice', 'mean', 'means', 'difference', 'between', 'simple', 'terms',
  'explain', 'today', 'first', 'second', 'third', 'let', 'lets', 'one', 'two', 'three',
  'to', 'me', 'in', 'on', 'at', 'by', 'of', 'or', 'as', 'is', 'be', 'do', 'so', 'up', 'we', 'he', 'my', 'us', 'if', 'an',
  // Korean conversational / filler / particle stems
  '응', '네', '예', 'ㅇㅇ', '오키', '오케이', '좋아', '좋아요', '알겠어', '알겠습니다',
  '고마워', '고맙습니다', '감사', '감사해', '감사합니다', '계속', '진행', '진행해', '진행해줘',
  '허용', '옵션', '정도', '같아', '같은데', '잠깐만', '잠깐', '방금', '다시', '말한', '설명',
  '설명해줘', '설명해줄래', '알려줘', '해줘', '해주세요', '부탁해', '부탁합니다', '좀', '그냥',
  '그렇게', '이거', '그거', '저거', '말고', '아니', '맞아', '맞아요', '가자', '하자', '할게',
  '뭐야', '뭔가요', '무엇', '차이', '차이점', '개념', '간단하게', '간단히', '어떨까', '어때',
  '오늘', '내일', '어제', '현재', '우리', '에서', '으로', '이랑', '하고', '그리고', '다음',
  '까지', '통해', '대한', '위한', '관련', '방법', '하는',
]);

// Conversational / non-skill pre-gate regexes (strictly language/discourse patterns, zero tool/skill names)
const CHOICE_ENUM_RE = /(?:^|[\s,])\d+\s*[.)]\s*[a-e](?=$|[\s,.)])/i;
const CHOICE_OPTION_KO_EN_RE = /\b(?:option\s*[a-e1-9]|choice\s*[a-e1-9])\b|[1-9]\s*번\s*(?:옵션|으로|로|선택|가자)|(?:첫|두|세)\s*번째\s*(?:옵션|선택|안|항목|걸로|거로|것으로|것|거|걸|로|으로)/i;
const CHOICE_ORDINAL_SHORT_KO_RE = /(?:[1-9]\s*번|첫\s*번째|두\s*번째|세\s*번째)/i;
const META_FOLLOWUP_KO_RE = /(?:방금\s*(?:말한|설명한|보여준)|다시\s*설명|그거\s*말고|그렇게\s*(?:진행|해줘|하자)|계속\s*진행)/i;
const PURE_CONCEPT_QA_RE = /(?:차이점?이?\s*뭐야|개념\s*(?:간단|쉽게)?\s*설명|무슨\s*뜻이야|what\s+is\s+the\s+difference\s+between|what\s+does\s+[^?]+\s+mean\b|explain\s+[^?]+\s+in\s+simple\s+terms)/i;

let cachedIndex = null;
let cachedIndexPath = null;
let cachedIndexMtimeMs = 0;

function rawWordsForIndex(text) {
  const lower = String(text || '').toLowerCase();
  const raw = lower.match(/[a-z0-9][a-z0-9.+#/-]*|[가-힣]+/g) || [];
  const out = [];
  for (const tok of raw) {
    if (/^\d+$/.test(tok)) continue;
    if (/^[가-힣]+$/.test(tok)) {
      if (tok.length >= 2) out.push(tok);
      if (tok.length >= 3) {
        const stem = tok.replace(/(?:에서|으로|이랑|까지|부터|하고|해서|처럼|보다|은|는|이|가|을|를|도|만|와|과|랑|로|에|의)$/, '');
        if (stem.length >= 2 && stem !== tok) out.push(stem);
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

export function buildRuntimeCorpusMeta(entries = []) {
  const docCount = entries.length || 1;
  const df = new Map();
  let totalLen = 0;
  for (const e of entries) {
    const posStr = [
      e.name || '',
      e.category || '',
      e.subcategory || '',
      ...(Array.isArray(e.tags) ? e.tags : []),
      ...(Array.isArray(e.triggers) ? e.triggers : []),
      e.positiveText || e.description || '',
      e.toonHint || '',
    ].join(' ');
    const toks = rawWordsForIndex(posStr);
    totalLen += toks.length;
    for (const t of new Set(toks)) {
      df.set(t, (df.get(t) || 0) + 1);
    }
  }
  const idf = {};
  for (const [term, count] of df.entries()) {
    idf[term] = Number(Math.log(1 + (docCount - count + 0.5) / (count + 0.5)).toFixed(4));
  }
  const medianIdf = Number(
    Math.min(3.8, Math.max(1.8, Math.log(1 + docCount / Math.max(2, docCount * 0.03)))).toFixed(4),
  );
  const maxAnchorDf = Math.max(8, Math.floor(0.10 * docCount));
  const anchorTerms = new Set();
  for (const e of entries) {
    const structStr = [
      e.name || '',
      e.category || '',
      e.subcategory || '',
      ...(Array.isArray(e.tags) ? e.tags : []),
      ...(Array.isArray(e.triggers) ? e.triggers : []),
    ].join(' ');
    for (const tok of rawWordsForIndex(structStr)) {
      if (GENERIC_STRUCT_STOP.has(tok) || STOPWORDS.has(tok)) continue;
      if ((df.get(tok) || 0) <= maxAnchorDf) anchorTerms.add(tok);
    }
  }
  return {
    bm25: { docCount, avgDocLen: (totalLen / docCount) || 1, medianIdf, idf },
    anchorTerms,
  };
}

export function loadOfflineRoutingIndex(indexPath = DEFAULT_ROUTING_INDEX_PATH) {
  try {
    if (!existsSync(indexPath)) return null;
    const st = statSync(indexPath);
    if (cachedIndex && cachedIndexPath === indexPath && cachedIndexMtimeMs === st.mtimeMs) {
      return cachedIndex;
    }
    const meta = JSON.parse(readFileSync(indexPath, 'utf8'));
    let vectors = null;
    if (meta.vectorsFile && meta.dim > 0) {
      const binPath = join(dirname(indexPath), meta.vectorsFile);
      if (existsSync(binPath)) {
        const buf = readFileSync(binPath);
        vectors = new Float32Array(buf.buffer, buf.byteOffset, buf.byteLength / 4);
      }
    }
    const byName = new Map();
    const skillNames = new Set();
    const rawSkills = meta.skills || [];
    for (let i = 0; i < rawSkills.length; i++) {
      const s = rawSkills[i];
      byName.set(s.name, { ...s, _idx: i });
      skillNames.add(s.name);
    }

    // Build member -> complementary sibling set from relationshipGroups (excluding adjacent/alternative modes)
    const companionsBySkill = new Map();
    for (const group of Object.values(meta.relationshipGroups || {})) {
      const isTypedObj = group && typeof group === 'object' && !Array.isArray(group);
      const mode = isTypedObj ? String(group.mode || '').toLowerCase() : '';
      if (isTypedObj && mode && !COMPLEMENTARY_REL_MODES.has(mode)) continue;
      const members = Array.isArray(group?.members) ? group.members : (Array.isArray(group) ? group : []);
      for (const m of members) {
        if (!companionsBySkill.has(m)) companionsBySkill.set(m, new Set());
        for (const other of members) {
          if (other !== m) companionsBySkill.get(m).add(other);
        }
      }
    }

    const fallbackMeta = (!meta.bm25 || !Array.isArray(meta.anchorTerms)) ? buildRuntimeCorpusMeta(rawSkills) : null;
    const bm25 = meta.bm25 || fallbackMeta.bm25;
    const anchorTerms = Array.isArray(meta.anchorTerms) ? new Set(meta.anchorTerms) : fallbackMeta.anchorTerms;

    const categoryCentroids = new Map();
    if (meta.categoryCentroids && typeof meta.categoryCentroids === 'object') {
      for (const [cat, arr] of Object.entries(meta.categoryCentroids)) {
        if (Array.isArray(arr) && arr.length > 0) {
          categoryCentroids.set(cat, Float32Array.from(arr));
        }
      }
    }

    cachedIndex = { meta, vectors, byName, skillNames, companionsBySkill, bm25, anchorTerms, categoryCentroids, indexPath };
    cachedIndexPath = indexPath;
    cachedIndexMtimeMs = st.mtimeMs;
    return cachedIndex;
  } catch {
    return null;
  }
}

export function tokenizeClean(text) {
  const lower = String(text || '').toLowerCase();
  const raw = lower.match(/[a-z0-9][a-z0-9.+#/-]*|[가-힣]+/g) || [];
  const out = [];
  const seen = new Set();
  const add = t => {
    if (!t || STOPWORDS.has(t) || seen.has(t)) return;
    if (/^\d+$/.test(t) || (/^[a-z0-9]+$/.test(t) && t.length < 2)) return;
    if (/^[가-힣]$/.test(t) && !SINGLE_CHAR_KO_TECH.has(t)) return;
    seen.add(t);
    out.push(t);
  };

  for (const tok of raw) {
    if (/^[가-힣]$/.test(tok) && !SINGLE_CHAR_KO_TECH.has(tok)) continue;
    let clean = tok;
    if (/^[가-힣]{2,}$/.test(tok)) {
      const stripped = tok.replace(/(?:에서|으로|이랑|까지|부터|하고|해서|처럼|보다|은|는|이|가|을|를|도|만|와|과|랑|로|에|의)$/, '');
      if (stripped.length >= 2 || SINGLE_CHAR_KO_TECH.has(stripped)) clean = stripped;
    }
    add(clean);
    if (clean !== tok) add(tok);
    if (/[/-]/.test(tok)) {
      for (const part of tok.split(/[/-]+/)) {
        if (part.length >= 2) add(part);
      }
    }
  }
  return out;
}

function hasAnchorSignal(text, anchorTerms) {
  if (!anchorTerms || anchorTerms.size === 0) return false;
  for (const tok of tokenizeClean(text)) {
    if (anchorTerms.has(tok)) return true;
  }
  return false;
}

export function detectConversationalAbstention(task, knownSkillNames = null, anchorTerms = null) {
  const trimmed = String(task || '').trim();
  if (!trimmed || trimmed.length < 2) {
    return { abstain: true, reason: 'abstention-empty' };
  }

  const effectiveAnchors = anchorTerms || cachedIndex?.anchorTerms || null;
  const lower = trimmed.toLowerCase();
  if (knownSkillNames) {
    for (const m of lower.matchAll(/\b[a-z0-9]+(?:-[a-z0-9]+)+\b/g)) {
      if (knownSkillNames.has(m[0])) return { abstain: false, reason: null };
    }
  }

  if (hasAnchorSignal(trimmed, effectiveAnchors)) {
    return { abstain: false, reason: null };
  }

  if (CHOICE_ENUM_RE.test(trimmed) && trimmed.length <= 160) {
    return { abstain: true, reason: 'abstention-choice-reply' };
  }
  const tokens = tokenizeClean(trimmed);
  if (CHOICE_OPTION_KO_EN_RE.test(trimmed) && trimmed.length <= 90) {
    return { abstain: true, reason: 'abstention-option-selection' };
  }
  if (CHOICE_ORDINAL_SHORT_KO_RE.test(trimmed) && trimmed.length <= 40 && tokens.length <= 3) {
    return { abstain: true, reason: 'abstention-option-selection' };
  }
  if (META_FOLLOWUP_KO_RE.test(trimmed) && trimmed.length <= 80) {
    return { abstain: true, reason: 'abstention-meta-followup' };
  }

  if (tokens.length === 0) {
    return { abstain: true, reason: 'abstention-acknowledgment' };
  }

  if (trimmed.length <= 24 && tokens.length <= 1 && !/[/-]/.test(trimmed)) {
    const single = tokens[0];
    if (single.length <= 4 || /^(?:hello|thanks|great|sounds|looks|good|nice|cool|awesome|perfect|alright|gotcha|understood|ready|wait|stop|cancel)$/.test(single)) {
      return { abstain: true, reason: 'abstention-short-chat' };
    }
  }

  return { abstain: false, reason: null };
}

export function decomposeIntents(task, anchorTerms = null) {
  const full = String(task || '').trim();
  if (!full) return [];
  const effectiveAnchors = anchorTerms || cachedIndex?.anchorTerms || null;
  const rawParts = full
    .split(/(?:(?:\.|!|\?)\s+|\s+(?:그리고|및|그다음|다음으로|and then|and also|and|then)\s+|(?:하고|해서|한\s*뒤|한\s*다음|한\s*후|으면서|며)(?=[,\s])|[,;+\n]+)/i)
    .map(p => p.trim().replace(/[.!?]+$/, '').trim())
    .filter(p => p.length >= 3);

  const unique = [];
  const seen = new Set();
  for (const p of rawParts) {
    const k = p.toLowerCase();
    if (k === full.toLowerCase() || seen.has(k)) continue;
    if (/^(?:not|never|without|instead\s+of|rather\s+than|말고|없이|제외)\b/i.test(p)) continue;
    const toks = tokenizeClean(p);
    const hasAnchor = hasAnchorSignal(p, effectiveAnchors);
    if (toks.length < 2 && !(hasAnchor && p.length >= 3 && toks.length >= 1)) continue;
    if (!hasAnchor && p.length < 10) continue;
    seen.add(k);
    unique.push(p);
    if (unique.length >= 5) break;
  }
  return unique.length >= 2 ? unique : [];
}

/**
 * Detect explicit user negations in the prompt ("not Vercel", "not Unity", "without Docker",
 * "without reusing my logged-in Chrome tab", "rather than building a Looker dashboard",
 * "without rewriting our whole design token system").
 */
export function extractExplicitNegations(task) {
  const lower = String(task || '').toLowerCase();
  const negatedPhrases = [];
  const trimPositiveTail = s => s
    .replace(/\s+\b(?:using|via|with|by|for|and|then)\b[\s\S]*$/i, '')
    .trim();
  const patterns = [
    /\(\s*not\s+([^)]{2,50})\)/gi,
    /\b(?:not|never)\s+(?:using\s+|for\s+|a\s+|an\s+|the\s+)?([a-z0-9][a-z0-9._-]*(?:\s+[a-z0-9][a-z0-9._-]*){0,3})/gi,
    /\b(?:without|instead\s+of|rather\s+than)\s+([^,.;!?]{3,65})/gi,
    /([가-힣a-z0-9][가-힣a-z0-9\s._-]{1,30}?)\s*(?:말고|없이|제외하고|대신에)/gi,
  ];
  for (const re of patterns) {
    for (const m of lower.matchAll(re)) {
      const phrase = trimPositiveTail(m[1] || '');
      if (phrase.length >= 2) negatedPhrases.push(phrase);
    }
  }
  return negatedPhrases;
}

function matchesExplicitNegation(entryOrName, positiveText, negatedPhrases, opts = {}) {
  if (!negatedPhrases || !negatedPhrases.length) return false;
  const skillName = typeof entryOrName === 'string' ? entryOrName : (entryOrName?.name || '');
  if (!skillName) return false;
  const nameLower = skillName.toLowerCase();
  const idfMap = opts.bm25?.idf || null;
  const distinctiveIdfFloor = Math.min(3.8, opts.bm25?.medianIdf ?? 2.2);
  const nameParts = nameLower.split(/[-_]+/).filter(p => p.length >= 3 && !STOPWORDS.has(p));
  const distinctiveParts = nameParts.filter(p => {
    if (idfMap && Object.hasOwn(idfMap, p)) return idfMap[p] >= distinctiveIdfFloor;
    return !GENERIC_STRUCT_STOP.has(p);
  });

  for (const phrase of negatedPhrases) {
    if (phrase.includes(nameLower)) return true;
    // Any single high-IDF distinctive part of the skill's name mentioned in negation phrase
    for (const part of distinctiveParts) {
      if (new RegExp(`\\b${part.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'i').test(phrase)) {
        return true;
      }
    }
    // Multi-word conjunction of non-stop name parts (e.g. "design system" matching "design-system")
    if (nameParts.length >= 2) {
      let partHits = 0;
      for (const part of nameParts) {
        if (new RegExp(`\\b${part.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'i').test(phrase)) partHits++;
      }
      if (partHits >= Math.min(2, nameParts.length)) return true;
    }
  }

  // Dense semantic negation check (tight threshold + strict positive margin so shared domain nouns don't false-negate)
  if (opts.negVecs?.length && opts.flatVecs && opts.dim > 0 && opts.posVecIndex >= 0) {
    const posScore = opts.posQueryScore || 0;
    for (const nv of opts.negVecs) {
      const negMatch = dotAt(nv, opts.flatVecs, opts.posVecIndex, opts.dim);
      if (negMatch >= 0.68 && negMatch > posScore + 0.09) {
        return true;
      }
    }
  }
  return false;
}

/**
 * Corpus-IDF boundary-aware BM25 lexical scorer.
 * Scores strictly against positive fields (name, category, subcategory, tags, triggers,
 * positiveText, toonHint) — NEVER negativeText or hardcoded alias tables.
 */
export function scoreLexicalBoundaryAware(queryTokens, entry, corpusMeta = null) {
  if (!queryTokens.length) return 0;
  const nameLower = String(entry.name || '').toLowerCase();
  const nameTokens = new Set(nameLower.split(/[-_]+/));
  const tagTokens = new Set([
    ...(entry.tags || []),
    ...(entry.triggers || []),
  ].flatMap(t => String(t).toLowerCase().split(/[-_\s]+/)));
  const posLower = `${entry.positiveText || entry.description || ''} ${entry.toonHint || ''}`.toLowerCase();
  const catLower = `${entry.category || ''} ${entry.subcategory || ''}`.toLowerCase();

  const idfMap = corpusMeta?.idf || null;
  const avgDocLen = corpusMeta?.avgDocLen || 28;
  const docLen = Math.max(4, rawWordsForIndex(`${nameLower} ${catLower} ${posLower}`).length);
  const lengthNorm = 1 - 0.55 + 0.55 * (docLen / avgDocLen);

  let score = 0;
  let hits = 0;
  let highIdfHits = 0;
  const medianIdf = corpusMeta?.medianIdf ?? 2.0;

  for (const term of queryTokens) {
    const idf = idfMap && Object.hasOwn(idfMap, term) ? idfMap[term] : 1.0;
    const idfFactor = idfMap ? Math.max(0.35, Math.min(2.4, idf / Math.max(1.0, medianIdf))) : 1.0;
    let termScore = 0;
    const isHangul = /^[가-힣]+$/.test(term);

    if (term === nameLower) {
      termScore = Math.max(termScore, 5.0);
    } else if (nameTokens.has(term)) {
      termScore = Math.max(termScore, 2.8 * idfFactor);
    }

    if (tagTokens.has(term)) {
      termScore = Math.max(termScore, 1.8 * idfFactor);
    }

    if (isHangul) {
      if (term.length >= 2 && posLower.includes(term)) {
        termScore = Math.max(termScore, 1.5 * idfFactor);
      }
    } else if (term.length >= 3) {
      const escaped = term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      const re = new RegExp(`(?:^|[^a-z0-9])${escaped}(?:$|[^a-z0-9])`, 'i');
      if (re.test(posLower)) termScore = Math.max(termScore, (1.25 * idfFactor) / Math.sqrt(lengthNorm));
      else if (re.test(catLower)) termScore = Math.max(termScore, 0.85 * idfFactor);
    }

    if (termScore > 0) {
      score += termScore;
      hits++;
      if (!idfMap || idf >= medianIdf) highIdfHits++;
    }
  }

  if (hits >= 2) {
    const bonusBase = Math.min(2.5, (hits / queryTokens.length) * 2.0);
    const idfScale = highIdfHits > 0 ? 1.0 : 0.45;
    score += bonusBase * idfScale;
  }
  return score;
}

export function estimateTokens(text) {
  const s = String(text || '');
  let nonAscii = 0;
  let ascii = 0;
  for (let i = 0; i < s.length; i++) {
    if (s.charCodeAt(i) > 0x7f) nonAscii++;
    else ascii++;
  }
  return Math.ceil(nonAscii * 1.15 + ascii * 0.32);
}

export function compactTextForTokenBudget(text, maxTokens) {
  const clean = String(text || '').replace(/\s+/g, ' ').trim();
  const limit = Math.max(16, Math.floor(Number(maxTokens) || 0));
  if (!clean || estimateTokens(clean) <= limit) return clean;

  const sep = ' ... ';
  const sepTokens = estimateTokens(sep);
  const availTokens = Math.max(8, limit - sepTokens);
  const headBudget = Math.max(4, Math.floor(availTokens * 0.65));
  const tailBudget = Math.max(4, availTokens - headBudget);

  const takePrefix = (str, budget) => {
    let lo = 0;
    let hi = str.length;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (estimateTokens(str.slice(0, mid)) <= budget) lo = mid;
      else hi = mid - 1;
    }
    return str.slice(0, lo).trimEnd();
  };
  const takeSuffix = (str, budget) => {
    let lo = 0;
    let hi = str.length;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (estimateTokens(str.slice(str.length - mid)) <= budget) lo = mid;
      else hi = mid - 1;
    }
    return str.slice(str.length - lo).trimStart();
  };

  let head = takePrefix(clean, headBudget);
  let tail = takeSuffix(clean, tailBudget);
  if (!tail) return head;
  if (!head) return tail;
  let out = `${head}${sep}${tail}`;
  let guard = 0;
  while (estimateTokens(out) > limit && guard++ < 16) {
    if (head.length >= tail.length && head.length > 4) head = head.slice(0, Math.floor(head.length * 0.85)).trimEnd();
    else if (tail.length > 4) tail = tail.slice(Math.ceil(tail.length * 0.15)).trimStart();
    else break;
    out = `${head}${sep}${tail}`;
  }
  return out;
}

function isContextSizeError(status, bodyText) {
  return status === 400 && /exceed_context_size|max context size/i.test(String(bodyText || ''));
}

export async function embedTexts(texts, { endpoint = DEFAULT_EMBED_ENDPOINT, model = DEFAULT_EMBED_MODEL, timeoutMs = 2500, maxTokens = 3000 } = {}) {
  const deadline = Date.now() + Math.max(100, timeoutMs);
  let budget = Math.max(256, Math.floor(Number(maxTokens) || 3000));
  for (let attempt = 0; attempt < 2; attempt++) {
    const remaining = deadline - Date.now();
    if (remaining <= 20) return null;
    const compacted = texts.map(t => compactTextForTokenBudget(t, budget));
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), remaining);
    try {
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model, input: compacted }),
        signal: controller.signal,
      });
      if (!res.ok) {
        if (attempt === 0 && res.status === 400) {
          const errText = await res.text().catch(() => '');
          if (isContextSizeError(res.status, errText)) {
            budget = Math.max(256, Math.floor(budget / 2));
            continue;
          }
        }
        return null;
      }
      const payload = await res.json();
      const rows = (payload.data || []).sort((a, b) => a.index - b.index);
      return rows.map(r => {
        const v = Float32Array.from(r.embedding);
        let norm = 0;
        for (let i = 0; i < v.length; i++) norm += v[i] * v[i];
        norm = Math.sqrt(norm) || 1;
        for (let i = 0; i < v.length; i++) v[i] /= norm;
        return v;
      });
    } catch {
      return null;
    } finally {
      clearTimeout(timer);
    }
  }
  return null;
}

function dotAt(qVec, flatVectors, vecIdx, dim) {
  if (!qVec || !flatVectors || dim <= 0 || qVec.length !== dim) return 0;
  const off = vecIdx * dim;
  if (off < 0 || off + dim > flatVectors.length) return 0;
  let sum = 0;
  for (let i = 0; i < dim; i++) sum += qVec[i] * flatVectors[off + i];
  return Number.isFinite(sum) ? sum : 0;
}

function dotPair(a, b) {
  if (!a || !b || a.length !== b.length) return 0;
  let sum = 0;
  for (let i = 0; i < a.length; i++) sum += a[i] * b[i];
  return Number.isFinite(sum) ? sum : 0;
}

const EDIT_MUTATE_INTENT_RE = /(?:편집|수정|치환|바꿔|바꾸|변경|덮어쓰|작성\s*저장|\bedit(?:ing)?\b|\bmodif(?:y|ying)\b|\breplace\b|\bmutate\b|\bwrite\s+back\b)/i;
const READ_ONLY_SKILL_RE = /\b(?:read[-\s]?only|read\/convert\s+only|read\/diff\/convert\s+only|parse[-\s]?only|do not use for (?:binary )?editing|for (?:binary )?editing[^.;]{0,50}\buse\b)/i;
const LOCAL_OSS_INTENT_RE = /(?:로컬|오픈소스|무료\s*로컬|\blocal\b|\bopen[- ]?source\b|\bself[- ]?hosted\b)/i;
const PAID_CLOUD_ONLY_RE = /\b(?:paid\s+cloud|commercial\s+api|hosted\s+saas|subscription\s+required|requires?\s+a?\s*paid\s+(?:account|api|subscription))\b/i;

/**
 * General capability & uniform vertical domain polarity veto (zero skill-name hardcoding):
 *  - Prevents read-only/parse-only skills from leaking onto binary edit/mutate prompts
 *  - Suppresses paid-cloud-only tools when the prompt explicitly requests local/open-source tools
 *  - Applies uniform category-centroid isolation across ALL taxonomy verticals when a skill's
 *    category trails the prompt's winning category centroid without direct lexical overlap
 */
export function matchesFunctionalPolarityVeto(task, entry, opts = {}) {
  const prompt = String(task || '');
  const desc = `${entry?.positiveText || ''} ${entry?.negativeText || ''}`;
  let penalty = 0;
  let hardVeto = false;

  const isReadOnly = Boolean(entry?.capabilities?.readOnly) || READ_ONLY_SKILL_RE.test(desc);
  if (EDIT_MUTATE_INTENT_RE.test(prompt) && isReadOnly) {
    penalty += 0.65;
    hardVeto = true;
  }

  const isPaidCloud = Boolean(entry?.capabilities?.paidCloud)
    || (PAID_CLOUD_ONLY_RE.test(desc) && !/\b(?:open[- ]?source|self[- ]?hosted|local)\b/i.test(entry?.positiveText || ''));
  if (LOCAL_OSS_INTENT_RE.test(prompt) && isPaidCloud) {
    penalty += 0.35;
  }

  const categoryGap = Number(opts?.categoryGap || 0);
  const hasStrongLexical = Boolean(opts?.hasStrongLexical);
  if (categoryGap > 0.08 && !hasStrongLexical) {
    const isolation = Math.min(0.45, (categoryGap - 0.08) * 2.5);
    penalty += isolation;
    if (categoryGap >= 0.16) hardVeto = true;
  }

  return { penalty, hardVeto };
}

/**
 * Stage 1: Hybrid Multi-Intent Retrieval + Negative-Trigger Veto + Semantic Floor
 */
export async function retrieveHybridShortlist(task, catalogSkills, {
  shortlistLimit = 18,
  openspacePriorMap = null,
  indexPath = DEFAULT_ROUTING_INDEX_PATH,
  embedEndpoint = DEFAULT_EMBED_ENDPOINT,
  embedModel = DEFAULT_EMBED_MODEL,
  disableDense = false,
} = {}) {
  const t0 = performance.now();
  const offline = loadOfflineRoutingIndex(indexPath);
  const runtimeMeta = offline ? null : buildRuntimeCorpusMeta(catalogSkills);
  const bm25Meta = offline?.bm25 || runtimeMeta.bm25;
  const anchorTerms = offline?.anchorTerms || runtimeMeta.anchorTerms;
  const knownSkillNames = offline?.skillNames || new Set(catalogSkills.map(s => s.name));

  // Stage 0: Deterministic conversational / choice-reply abstention pre-gate
  const preAbstain = detectConversationalAbstention(task, knownSkillNames, anchorTerms);
  if (preAbstain.abstain) {
    return {
      abstained: true,
      abstainReason: preAbstain.reason,
      subQueries: [],
      candidates: [],
      denseActive: false,
      stats: { maxDense: 0, denseGap: 0, maxLex: 0, stage1Ms: performance.now() - t0 },
    };
  }

  const subQueries = decomposeIntents(task, anchorTerms);
  const isMultiIntent = subQueries.length >= 2;
  const negatedPhrases = extractExplicitNegations(task);
  const fullTokens = tokenizeClean(task);
  const subTokenLists = subQueries.map(q => tokenizeClean(q));

  // Map catalogSkills onto index entries (fallback to raw catalog if offline index missing)
  const items = catalogSkills.map(skill => {
    const idxEntry = offline?.byName.get(skill.name) || null;
    return {
      skill,
      entry: idxEntry || {
        name: skill.name,
        category: skill.category || '',
        subcategory: skill.subcategory || '',
        path: skill.path || `${skill.name}/SKILL.md`,
        tags: skill.tags || [],
        triggers: skill.triggers || [],
        positiveText: skill.description || '',
        negativeText: '',
        redirects: [],
        toonHint: '',
        posVecIndex: -1,
        negVecIndex: -1,
      },
    };
  });

  // Batch embed [fullPrompt, ...subQueries, ...negatedPhrases] in ONE HTTP round-trip
  let allQueryVecs = null;
  const dim = offline?.meta.dim || 0;
  const canDense = !disableDense && Boolean(offline?.vectors && dim > 0);
  if (canDense) {
    const textsToEmbed = [task, ...subQueries, ...negatedPhrases];
    allQueryVecs = await embedTexts(textsToEmbed, { endpoint: embedEndpoint, model: embedModel });
  }
  const subQueryEnd = 1 + subQueries.length;
  const qVecs = allQueryVecs ? allQueryVecs.slice(0, subQueryEnd) : null;
  const negVecs = allQueryVecs && negatedPhrases.length ? allQueryVecs.slice(subQueryEnd) : null;
  const denseActive = Boolean(qVecs && qVecs.length >= 1 && qVecs[0]?.length === dim);
  const flatVecs = offline?.vectors || null;
  const negOffset = offline?.meta.negOffset || 0;
  const globalMeanHub = Number(offline?.meta.globalMeanHub || 0);

  // Precompute category-centroid similarities per active query vector (uniform across all categories)
  const catCentroids = offline?.categoryCentroids || null;
  const bestCatGapByCategory = new Map();
  if (denseActive && catCentroids && catCentroids.size > 0) {
    const queryVecsForCat = isMultiIntent ? qVecs : [qVecs[0]];
    const maxSimByCat = new Map();
    let globalBestCatSim = -1;
    for (const [cat, centroid] of catCentroids.entries()) {
      let bestForCat = -1;
      for (const qv of queryVecsForCat) {
        const s = dotPair(qv, centroid);
        if (s > bestForCat) bestForCat = s;
      }
      maxSimByCat.set(cat, bestForCat);
      if (bestForCat > globalBestCatSim) globalBestCatSim = bestForCat;
    }
    for (const [cat, sim] of maxSimByCat.entries()) {
      bestCatGapByCategory.set(cat, Math.max(0, globalBestCatSim - sim));
    }
  }

  // Score every skill across hubness-corrected dense + IDF BM25 + negative boundary
  const scored = items.map(({ skill, entry }) => {
    const lexFull = scoreLexicalBoundaryAware(fullTokens, entry, bm25Meta);
    let lexSubMax = 0;
    const lexBySub = subTokenLists.map(toks => {
      const s = scoreLexicalBoundaryAware(toks, entry, bm25Meta);
      if (s > lexSubMax) lexSubMax = s;
      return s;
    });
    const lexScore = isMultiIntent ? Math.max(lexFull, lexSubMax * 1.15) : lexFull;

    let denseFull = 0;
    let denseSubMax = 0;
    let denseBySub = [];
    let negSim = 0;
    const hubBias = typeof entry.hubScore === 'number' ? 0.5 * (entry.hubScore - globalMeanHub) : 0;

    if (denseActive && entry.posVecIndex >= 0) {
      denseFull = dotAt(qVecs[0], flatVecs, entry.posVecIndex, dim) - hubBias;
      if (isMultiIntent) {
        denseBySub = qVecs.slice(1).map(sv => dotAt(sv, flatVecs, entry.posVecIndex, dim) - hubBias);
        denseSubMax = Math.max(...denseBySub);
      }
      if (entry.negVecIndex >= 0) {
        negSim = dotAt(qVecs[0], flatVecs, negOffset + entry.negVecIndex, dim);
        if (isMultiIntent) {
          for (const sv of qVecs.slice(1)) {
            const ns = dotAt(sv, flatVecs, negOffset + entry.negVecIndex, dim);
            if (ns > negSim) negSim = ns;
          }
        }
      }
    }

    const denseScore = isMultiIntent
      ? Math.max(denseFull, 0.30 * denseFull + 0.70 * denseSubMax)
      : denseFull;

    const explicitNegated = matchesExplicitNegation(entry, entry.positiveText, negatedPhrases, {
      bm25: bm25Meta,
      negVecs,
      flatVecs,
      dim,
      posVecIndex: entry.posVecIndex,
      posQueryScore: denseFull + hubBias,
    });
    const catGap = bestCatGapByCategory.get(entry.category || '') || 0;
    const polarityVeto = matchesFunctionalPolarityVeto(task, entry, {
      categoryGap: catGap,
      hasStrongLexical: lexScore >= 2.2,
    });
    const negMargin = denseActive && entry.negVecIndex >= 0 ? (negSim - (denseScore + hubBias)) : -1;
    const semanticNegVeto = negSim >= 0.56 && negMargin >= 0.01;
    let vetoPenalty = polarityVeto.penalty;
    if (explicitNegated) vetoPenalty += 0.55;
    if (semanticNegVeto) vetoPenalty += Math.min(0.42, (negMargin + 0.05) * 2.8);
    const openspacePrior = openspacePriorMap?.get(entry.name) || 0;
    return {
      skill,
      entry,
      lexFull,
      lexSubMax,
      lexBySub,
      lexScore,
      denseFull,
      denseSubMax,
      denseBySub,
      denseScore,
      negSim,
      negMargin,
      explicitNegated,
      functionalVeto: polarityVeto.hardVeto,
      semanticNegVeto,
      vetoPenalty,
      openspacePrior,
      rrf: 0,
      clauseOwner: -1,
    };
  });

  // Compute global dense distribution stats BEFORE veto/ranking for calibrated abstention
  let maxDense = 0;
  let denseGap = 0;
  let maxLex = 0;
  for (const s of scored) {
    if (s.lexScore > maxLex) maxLex = s.lexScore;
  }
  if (denseActive) {
    const byDenseDesc = [...scored].sort((a, b) => b.denseFull - a.denseFull);
    const topItem = byDenseDesc[0];
    maxDense = topItem?.denseFull || 0;
    const topSubcat = `${topItem?.entry.category || ''}/${topItem?.entry.subcategory || ''}`;
    const outsideSubcat = byDenseDesc.filter(s => `${s.entry.category || ''}/${s.entry.subcategory || ''}` !== topSubcat);
    const refIdx = Math.min(10, Math.max(0, outsideSubcat.length - 1));
    const refDense = outsideSubcat[refIdx]?.denseFull ?? byDenseDesc[Math.min(19, byDenseDesc.length - 1)]?.denseFull ?? 0;
    denseGap = maxDense - refDense;
    const maxEffectiveDense = Math.max(maxDense, ...scored.map(s => s.denseScore));

    const isPureConceptQa = PURE_CONCEPT_QA_RE.test(task) && !hasAnchorSignal(task, anchorTerms);
    if (isPureConceptQa && maxEffectiveDense < 0.57) {
      return {
        abstained: true,
        abstainReason: 'abstention-concept-qa',
        subQueries,
        candidates: [],
        denseActive: true,
        stats: { maxDense, maxEffectiveDense, denseGap, maxLex, stage1Ms: performance.now() - t0 },
      };
    }
    if (maxEffectiveDense < 0.495 && maxLex < 2.5) {
      return {
        abstained: true,
        abstainReason: 'abstention-semantic-floor',
        subQueries,
        candidates: [],
        denseActive: true,
        stats: { maxDense, maxEffectiveDense, denseGap, maxLex, stage1Ms: performance.now() - t0 },
      };
    }
    if (maxEffectiveDense < 0.522 && denseGap < 0.025 && maxLex < 2.0) {
      return {
        abstained: true,
        abstainReason: 'abstention-flat-distribution',
        subQueries,
        candidates: [],
        denseActive: true,
        stats: { maxDense, maxEffectiveDense, denseGap, maxLex, stage1Ms: performance.now() - t0 },
      };
    }
  } else if (maxLex <= 0) {
    return {
      abstained: true,
      abstainReason: 'abstention-no-lexical-signal',
      subQueries,
      candidates: [],
      denseActive: false,
      stats: { maxDense: 0, denseGap: 0, maxLex: 0, stage1Ms: performance.now() - t0 },
    };
  }

  // Reciprocal Rank Fusion (k = 60) across full dense, full lexical, sub-clause dense/lexical, and bounded OpenSpace prior
  const RRF_K = 60;
  const addRankList = (list, weight, limit = 60) => {
    for (let i = 0; i < Math.min(list.length, limit); i++) {
      list[i].rrf += weight / (RRF_K + i + 1);
    }
  };

  if (denseActive) {
    const byDenseFull = [...scored].sort((a, b) => (b.denseFull - b.vetoPenalty * 0.4) - (a.denseFull - a.vetoPenalty * 0.4));
    addRankList(byDenseFull, 1.5, 80);
  }
  const byLexFull = scored.filter(s => s.lexFull > 0).sort((a, b) => b.lexFull - a.lexFull);
  addRankList(byLexFull, denseActive ? 0.95 : 1.8, 60);

  // Per-clause ranking & guaranteed representation for multi-intent queries
  const clauseTopWinners = [];
  if (isMultiIntent) {
    const clauseWeight = 1.35 / subQueries.length;
    for (let ci = 0; ci < subQueries.length; ci++) {
      if (denseActive) {
        const bySubDense = [...scored].sort((a, b) =>
          ((b.denseBySub[ci] || 0) - b.vetoPenalty * 0.4) - ((a.denseBySub[ci] || 0) - a.vetoPenalty * 0.4)
        );
        addRankList(bySubDense, clauseWeight * 1.3, 40);
        let picked = 0;
        for (const cand of bySubDense) {
          if (cand.explicitNegated || cand.functionalVeto) continue;
          if ((cand.denseBySub[ci] || 0) >= 0.47) {
            if (cand.clauseOwner === -1) cand.clauseOwner = ci;
            clauseTopWinners.push({ cand, ci });
            if (++picked >= 3) break;
          }
        }
      }
      const bySubLex = scored.filter(s => (s.lexBySub[ci] || 0) > 0).sort((a, b) => (b.lexBySub[ci] || 0) - (a.lexBySub[ci] || 0));
      addRankList(bySubLex, clauseWeight * 0.95, 30);
      for (const cand of bySubLex.slice(0, 2)) {
        if (!cand.explicitNegated && !cand.functionalVeto && (!denseActive || (cand.lexBySub[ci] || 0) >= 2.2)) {
          if (cand.clauseOwner === -1) cand.clauseOwner = ci;
          clauseTopWinners.push({ cand, ci });
        }
      }
    }
  }

  // Bounded internal OpenSpace prior boost (strictly capped at 0.004 RRF so weak lexical priors never override semantic retrieval)
  if (openspacePriorMap && openspacePriorMap.size > 0) {
    for (const s of scored) {
      if (s.openspacePrior > 0 && !s.explicitNegated && !s.functionalVeto) {
        const clampedPrior = Math.min(1, Math.max(0, s.openspacePrior));
        s.rrf += 0.004 * clampedPrior;
      }
    }
  }

  // Redirect boost: if a high-dense skill was vetoed (negative boundary / functional polarity hit), nudge its validated redirect targets!
  const byNameScored = new Map(scored.map(s => [s.entry.name, s]));
  for (const s of scored) {
    if ((s.semanticNegVeto || s.explicitNegated || s.functionalVeto) && s.entry.redirects?.length && (s.denseScore >= 0.46 || s.negSim >= 0.50 || s.lexScore >= 2.0)) {
      for (const red of s.entry.redirects) {
        for (const targetName of red.targets || []) {
          const target = byNameScored.get(targetName);
          if (target && !target.explicitNegated && !target.functionalVeto && (!denseActive || target.denseScore >= 0.42 || target.lexScore >= 1.5)) {
            target.rrf += 0.014;
          }
        }
      }
    }
  }

  // Apply veto penalty to RRF ordering
  for (const s of scored) {
    if (s.explicitNegated || s.functionalVeto) s.rrf *= 0.12;
    else if (s.semanticNegVeto || s.vetoPenalty > 0) s.rrf *= Math.max(0.30, 1 - s.vetoPenalty * 1.4);
  }

  scored.sort((a, b) => b.rrf - a.rrf || b.denseScore - a.denseScore || b.lexScore - a.lexScore);

  // Build diverse shortlist: interleave per-clause winners first on multi-intent prompts so
  // every sub-intent enters Stage 2 before filling remaining slots by global RRF, with a
  // subcategory diversity cap so one loud domain cannot monopolize a compound prompt's slots.
  const selected = [];
  const selectedNames = new Set();
  const subcatCounts = new Map();
  const limit = isMultiIntent
    ? Math.min(Math.max(shortlistLimit, 20), 24)
    : Math.min(Math.max(shortlistLimit, 14), 18);
  const maxPerSubcat = isMultiIntent ? 4 : 7;
  const subcatKey = cand => `${cand.entry.category || ''}/${cand.entry.subcategory || ''}`;
  const trySelect = cand => {
    if (!cand || selectedNames.has(cand.entry.name) || cand.explicitNegated || cand.functionalVeto || selected.length >= limit) return false;
    const k = subcatKey(cand);
    const cnt = subcatCounts.get(k) || 0;
    if (cnt >= maxPerSubcat) return false;
    selected.push(cand);
    selectedNames.add(cand.entry.name);
    subcatCounts.set(k, cnt + 1);
    return true;
  };

  if (isMultiIntent) {
    // Round-robin pick top 3 winners per clause first (preserving both dense & lexical hits)
    const byClause = new Map();
    for (const { cand, ci } of clauseTopWinners) {
      if (!byClause.has(ci)) byClause.set(ci, []);
      const arr = byClause.get(ci);
      if (!arr.includes(cand)) arr.push(cand);
    }
    for (let rank = 0; rank < 3; rank++) {
      for (let ci = 0; ci < subQueries.length; ci++) {
        const list = byClause.get(ci) || [];
        trySelect(list[rank]);
      }
    }
  }

  for (const cand of scored) {
    if (selected.length >= limit) break;
    if (denseActive ? (cand.denseScore < 0.42 && cand.lexScore < 1.5) : (cand.lexScore <= 0)) continue;
    trySelect(cand);
  }

  return {
    abstained: selected.length === 0,
    abstainReason: selected.length === 0 ? 'abstention-empty-shortlist' : null,
    subQueries,
    isMultiIntent,
    hasKorean: /[가-힣]/.test(task),
    candidates: selected,
    denseActive,
    companionsBySkill: offline?.companionsBySkill || new Map(),
    stats: {
      maxDense: Number(maxDense.toFixed(4)),
      denseGap: Number(denseGap.toFixed(4)),
      maxLex: Number(maxLex.toFixed(2)),
      stage1Ms: Number((performance.now() - t0).toFixed(1)),
      negatedPhrases,
    },
  };
}

/**
 * Build calibrated Stage-2 qev-0.8b questions:
 *  - NO `which` single-choice softmax (prevents multi-intent cannibalization!)
 *  - Full positive description + explicit `not_for` boundary exclusions (prevents false positives!)
 *  - Includes `ko_hints` for Korean prompts so 0.8B SLM bridges brand/domain terms cleanly
 *  - Improved `gate::prose_suffices` wording
 */
export function buildCalibratedStage2Questions(task, stage1Candidates, { includeGate = true } = {}) {
  const questions = {};
  if (includeGate) {
    questions['gate::prose_suffices'] = {
      type: 'noul',
      instructions: "Can a knowledgeable assistant answer the user's request completely in plain prose (e.g. a greeting, choice reply, confirmation, or simple general concept explanation) WITHOUT loading any specialized domain skill workflow?",
      state: {
        request: task,
        top_candidate_names: stage1Candidates.slice(0, 6).map(c => c.entry.name),
      },
    };
  }
  for (const c of stage1Candidates) {
    const candidateState = {
      name: c.entry.name,
      category: `${c.entry.category}/${c.entry.subcategory}`,
      purpose: (c.entry.positiveText || c.skill.description || '').slice(0, 400),
    };
    if (c.entry.negativeText) {
      candidateState.not_for_exclusions = c.entry.negativeText.slice(0, 240);
    }
    if (c.entry.tags?.length) {
      candidateState.tags = c.entry.tags.slice(0, 8);
    }
    questions[`fits::${c.entry.name}`] = {
      type: 'noul',
      instructions: `Does the skill \`${c.entry.name}\` genuinely help accomplish at least one concrete part of the user's \`request\`, without falling under its \`not_for_exclusions\`?`,
      state: {
        request: task,
        candidate: candidateState,
      },
    };
  }
  return questions;
}

export function rerankLogitToProb(logit) {
  if (!Number.isFinite(logit)) return 0;
  // Centered calibration across bge-reranker-v2-m3 raw logit range [-11, +6]:
  //   +4.0 -> 0.924, 0.0 -> 0.569, -1.5 -> 0.365, -3.5 -> 0.159, -5.0 -> 0.076, -8.0 -> 0.015
  return 1 / (1 + Math.exp(-(logit + 0.5) / 1.8));
}

function buildRerankDoc(c) {
  // NEVER inject `negativeText` ("NOT FOR: ...") into the cross-encoder doc — cross-encoders
  // attend to mentioned keywords rather than logically negating them. Negative boundary vetoes
  // are handled by Stage-1's dedicated `negVecIndex` + explicit/polarity veto filters.
  const pos = (c.entry.positiveText || c.skill.description || '').replace(/\s+/g, ' ').trim().slice(0, 240);
  const trigs = Array.isArray(c.entry.triggers) && c.entry.triggers.length
    ? ` | ${c.entry.triggers.slice(0, 4).join(', ')}`
    : '';
  const tags = (c.entry.tags || []).slice(0, 6).join(', ');
  return `${c.entry.name} (${c.entry.category}/${c.entry.subcategory}): ${pos}${tags ? ` [${tags}]` : ''}${trigs}`;
}

async function fetchRerankBatch(query, documents, {
  endpoint,
  model,
  timeoutMs,
  maxQueryTokens = 140,
  maxDocTokens = 110,
}) {
  if (!documents.length) return null;
  const deadline = Date.now() + Math.max(100, timeoutMs);
  let qBudget = Math.max(64, Math.floor(Number(maxQueryTokens) || 140));
  let dBudget = Math.max(64, Math.floor(Number(maxDocTokens) || 110));
  for (let attempt = 0; attempt < 2; attempt++) {
    const remaining = deadline - Date.now();
    if (remaining <= 20) return null;
    const compactedQuery = compactTextForTokenBudget(query, qBudget);
    const compactedDocs = documents.map(d => compactTextForTokenBudget(d, dBudget));
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), remaining);
    try {
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model, query: compactedQuery, documents: compactedDocs }),
        signal: controller.signal,
      });
      if (!res.ok) {
        if (attempt === 0 && res.status === 400) {
          const errText = await res.text().catch(() => '');
          if (isContextSizeError(res.status, errText)) {
            qBudget = Math.max(80, Math.floor(qBudget / 2));
            dBudget = Math.max(80, Math.floor(dBudget / 2));
            continue;
          }
        }
        return null;
      }
      const payload = await res.json();
      const rows = Array.isArray(payload.results) ? payload.results : [];
      if (rows.length !== documents.length) return null;
      const logits = new Array(documents.length).fill(-10);
      for (const r of rows) {
        if (Number.isInteger(r.index) && r.index >= 0 && r.index < documents.length && Number.isFinite(r.relevance_score)) {
          logits[r.index] = r.relevance_score;
        }
      }
      return logits;
    } catch {
      return null;
    } finally {
      clearTimeout(timer);
    }
  }
  return null;
}

/**
 * Stage 2A: Multilingual Cross-Encoder Reranking via local BAAI/bge-reranker-v2-m3.
 *  - Single-intent / compact prompts: ONE batched /v1/rerank call across Stage-1 candidates (~300-420ms on Metal).
 *  - Long compound multi-intent prompts: Parallel full-query + top-3 clause batches (6 candidates/clause),
 *    blended as `effectiveLogit = 0.52 * fullLogit + 0.48 * max(fullLogit, maxSubLogit)` so secondary intents
 *    get a strong lift without allowing domain-mismatched isolated clause matches to hijack full-query context.
 *  - Returns `null` on timeout/connection failure so caller falls back seamlessly to qev-0.8b.
 */
export async function rerankWithCrossEncoder(task, stage1, {
  endpoint = DEFAULT_RERANK_ENDPOINT,
  model = DEFAULT_RERANK_MODEL,
  timeoutMs = Number(process.env.JEV_RERANK_TIMEOUT_MS) || 2600,
} = {}) {
  const candidates = stage1?.candidates || [];
  if (!candidates.length) return null;
  const t0 = performance.now();
  const docs = candidates.map(c => buildRerankDoc(c));
  const useClauseRerank = Boolean(stage1.isMultiIntent && String(task || '').trim().length >= 50);
  const subQueries = useClauseRerank ? (stage1.subQueries || []).slice(0, 3) : [];
  const perClauseDocs = 5;

  const fullPromise = fetchRerankBatch(task, docs, { endpoint, model, timeoutMs });

  const clauseSpecs = subQueries.map((sq, ci) => {
    const idxs = candidates
      .map((c, idx) => ({
        idx,
        aff: (c.clauseOwner === ci ? 0.25 : 0) + (c.denseBySub?.[ci] || 0) + Math.min(0.4, (c.lexBySub?.[ci] || 0) * 0.08),
      }))
      .sort((a, b) => b.aff - a.aff)
      .slice(0, Math.min(perClauseDocs, candidates.length))
      .map(x => x.idx);
    return { ci, sq, idxs, docs: idxs.map(i => docs[i]) };
  });

  const [fullLogits, ...clauseLogitLists] = await Promise.all([
    fullPromise,
    ...clauseSpecs.map(spec => fetchRerankBatch(spec.sq, spec.docs, {
      endpoint,
      model,
      timeoutMs,
      maxQueryTokens: 96,
      maxDocTokens: 100,
    })),
  ]);

  if (!fullLogits) return null;

  const byName = new Map();
  for (let i = 0; i < candidates.length; i++) {
    const name = candidates[i].entry.name;
    const fullLogit = fullLogits[i];
    const subLogits = new Array(subQueries.length).fill(null);
    let maxSubLogit = -Infinity;
    for (let s = 0; s < clauseSpecs.length; s++) {
      const list = clauseLogitLists[s];
      if (!list) continue;
      const pos = clauseSpecs[s].idxs.indexOf(i);
      if (pos !== -1) {
        subLogits[s] = list[pos];
        if (list[pos] > maxSubLogit) maxSubLogit = list[pos];
      }
    }
    // Context-preserving blend: boosts genuine secondary intents while preventing
    // an isolated sub-clause from overriding a strong full-query domain mismatch.
    const bestLogit = Number.isFinite(maxSubLogit)
      ? (0.52 * fullLogit + 0.48 * Math.max(fullLogit, maxSubLogit))
      : fullLogit;
    byName.set(name, {
      fullLogit,
      maxSubLogit: Number.isFinite(maxSubLogit) ? maxSubLogit : null,
      bestLogit,
      subLogits,
      prob: rerankLogitToProb(bestLogit),
    });
  }

  return {
    byName,
    model,
    endpoint,
    rerankMs: Number((performance.now() - t0).toFixed(1)),
    clauseBatches: clauseSpecs.length,
  };
}

function summarizeFitReason(entry, skill) {
  const src = (entry?.positiveText || skill?.description || '').replace(/\s+/g, ' ').trim();
  const firstSentence = src.split(/(?<=[.!?])\s+/)[0] || src;
  return firstSentence.length > 115 ? `${firstSentence.slice(0, 112).trim()}...` : firstSentence;
}

/**
 * Stage 3: Fuse Stage-1 hybrid signals + Stage-2 (cross-encoder reranker OR calibrated qev `fits`)
 * + Redirect-Sibling Dominance + dynamic Score/Logit-Cliff cutoff + companion promotion + 2-stage deferred formatting.
 */
export function finalizeDynamicSelection({
  stage1,
  rerankScores = null,
  qevAnswers = null,
  topK = 10,
  catalogRoot = null,
  task = '',
}) {
  const { candidates, denseActive, isMultiIntent, hasKorean, subQueries, companionsBySkill, stats } = stage1;
  if (!candidates.length) {
    return { topK: [], gate: 0, abstained: true, reason: stage1.abstainReason || 'abstention-empty' };
  }

  const rerankActive = Boolean(rerankScores?.byName && rerankScores.byName.size > 0);
  const maxLex = Math.max(1, ...candidates.map(c => c.lexScore));
  const proseSuffices = qevAnswers?.['gate::prose_suffices']?.probability ?? null;
  const gateScore = proseSuffices !== null ? (1 - proseSuffices) : null;

  // Compute unified calibrated score per candidate
  const ranked = candidates.map(c => {
    const rr = rerankActive ? (rerankScores.byName.get(c.entry.name) || null) : null;
    const fitsRaw = qevAnswers?.[`fits::${c.entry.name}`]?.probability ?? null;
    // Calibrate BGE-M3 cosine [0.42 .. 0.78] -> [0 .. 1]
    const denseCal = denseActive ? Math.max(0, Math.min(1, (c.denseScore - 0.42) / 0.34)) : 0;
    const lexCal = Math.min(1, c.lexScore / Math.max(4.5, maxLex));
    const rrfCal = Math.min(1, c.rrf / 0.045);

    let score;
    if (rr !== null) {
      if (denseActive) {
        score = 0.46 * rr.prob + 0.36 * denseCal + 0.11 * lexCal + 0.07 * rrfCal;
      } else {
        score = 0.72 * rr.prob + 0.20 * lexCal + 0.08 * rrfCal;
      }
    } else if (fitsRaw !== null) {
      if (denseActive) {
        score = hasKorean
          ? (0.36 * fitsRaw + 0.44 * denseCal + 0.12 * lexCal + 0.08 * rrfCal)
          : (0.44 * fitsRaw + 0.38 * denseCal + 0.10 * lexCal + 0.08 * rrfCal);
      } else {
        score = (0.65 * fitsRaw + 0.25 * lexCal + 0.10 * rrfCal);
      }
    } else {
      score = denseActive
        ? (0.68 * denseCal + 0.20 * lexCal + 0.12 * rrfCal)
        : (0.75 * lexCal + 0.25 * rrfCal);
    }

    score = Math.max(0, score - c.vetoPenalty * 0.90);
    const isExpandedEntry = Boolean(c.entry.expanded || (Array.isArray(c.entry.tags) && c.entry.tags.includes('expanded-skill')));
    const taskLowForExp = String(task || stage1?.task || '').toLowerCase();
    if (isExpandedEntry && !taskLowForExp.includes(String(c.entry.name || '').toLowerCase())) {
      score = Math.max(0, score - 0.06);
    }

    const rawSkillPath = String(c.entry.path || `${c.entry.name}/SKILL.md`).replace(/\\/g, '/');
    const sourceSkillPath = c.entry.sourcePath ? String(c.entry.sourcePath).replace(/\\/g, '/') : null;
    const useSourceFallback = Boolean(
      catalogRoot
      && !existsSync(resolve(catalogRoot, rawSkillPath))
      && sourceSkillPath
      && existsSync(resolve(catalogRoot, sourceSkillPath))
    );
    const skillPath = useSourceFallback ? sourceSkillPath : rawSkillPath;
    const toonRel = skillPath.replace(/\/SKILL\.md$/, '/SKILL.toon');
    const resolvedPath = catalogRoot ? resolve(catalogRoot, skillPath) : `.agent-skills/${skillPath}`;
    const resolvedToon = catalogRoot ? resolve(catalogRoot, toonRel) : `.agent-skills/${toonRel}`;

    return {
      name: c.entry.name,
      category: c.entry.category,
      subcategory: c.entry.subcategory,
      score: Number(score.toFixed(4)),
      rerank: rr !== null ? Number(rr.prob.toFixed(4)) : null,
      rerankLogit: rr !== null ? Number(rr.bestLogit.toFixed(3)) : null,
      fits: fitsRaw !== null ? Number(fitsRaw.toFixed(4)) : null,
      dense: denseActive ? Number(c.denseScore.toFixed(4)) : null,
      lexical: Number(c.lexScore.toFixed(2)),
      vetoed: Boolean(c.explicitNegated || c.functionalVeto || c.semanticNegVeto),
      hasNegativeText: Boolean(c.entry.negativeText),
      redirects: c.entry.redirects || [],
      clauseOwner: c.clauseOwner,
      denseBySub: c.denseBySub,
      subLogits: rr?.subLogits || null,
      reason: summarizeFitReason(c.entry, c.skill),
      path: resolvedPath,
      toonPath: resolvedToon,
    };
  });

  // Redirect-Sibling Dominance (100% metadata-driven via entry.redirects, zero hardcoded names):
  // - Forward redirect (cand -> peer): if peer clearly beats cand, suppress cand.
  // - Reverse boundary sibling (peer -> cand): suppress cand only when cand itself declares boundary exclusions
  //   and peer overwhelmingly dominates cand (>= 3.5 logits), protecting complementary sibling pairs.
  const byNameRanked = new Map(ranked.map(r => [r.name, r]));
  const forwardRedirects = new Map();
  const reverseRedirects = new Map();
  const addLink = (map, a, b) => {
    if (!a || !b || a === b) return;
    if (!map.has(a)) map.set(a, new Set());
    map.get(a).add(b);
  };
  for (const r of ranked) {
    for (const red of r.redirects || []) {
      for (const targetName of red.targets || []) {
        addLink(forwardRedirects, r.name, targetName);
        addLink(reverseRedirects, targetName, r.name);
      }
    }
  }
  for (const cand of ranked) {
    if (cand.vetoed) continue;
    for (const peerName of forwardRedirects.get(cand.name) || []) {
      const peer = byNameRanked.get(peerName);
      if (!peer || peer.vetoed) continue;
      const isMutual = Boolean(forwardRedirects.get(peerName)?.has(cand.name));
      if (isMutual && rerankActive && cand.rerankLogit !== null && cand.rerankLogit >= -2.5) continue;
      const logitBeat = rerankActive
        && peer.rerankLogit !== null
        && cand.rerankLogit !== null
        && (peer.rerankLogit - cand.rerankLogit) >= 2.0
        && cand.rerankLogit < -0.5;
      const scoreBeat = (peer.score - cand.score) >= 0.18 && (!rerankActive || (cand.rerankLogit ?? -10) < -1.0);
      if (logitBeat || scoreBeat) {
        cand.vetoed = true;
        break;
      }
    }
    if (cand.vetoed || !cand.hasNegativeText) continue;
    for (const peerName of reverseRedirects.get(cand.name) || []) {
      const peer = byNameRanked.get(peerName);
      if (!peer || peer.vetoed) continue;
      const isMutual = Boolean(forwardRedirects.get(cand.name)?.has(peerName));
      if (isMutual && rerankActive && cand.rerankLogit !== null && cand.rerankLogit >= -2.5) continue;
      if (
        rerankActive
        && peer.rerankLogit !== null
        && cand.rerankLogit !== null
        && (peer.rerankLogit - cand.rerankLogit) >= 3.5
        && cand.rerankLogit < -1.5
      ) {
        cand.vetoed = true;
        break;
      }
    }
  }

  ranked.sort((a, b) => b.score - a.score || (b.rerank ?? b.fits ?? 0) - (a.rerank ?? a.fits ?? 0) || (b.dense ?? 0) - (a.dense ?? 0));

  const top1 = ranked.find(r => !r.vetoed) || ranked[0];

  // Abstention Check (Cross-Encoder OR qev gate)
  if (rerankActive) {
    if (
      top1.vetoed
      || top1.score < 0.28
      || ((top1.rerankLogit ?? -10) < -4.8 && (!denseActive || top1.dense < 0.56) && top1.lexical < 2.5)
    ) {
      return {
        topK: [],
        gate: top1.rerank,
        abstained: true,
        reason: 'abstention-rerank-floor',
        stage2Mode: 'bge-reranker-v2-m3',
        candidates: ranked.map(({ denseBySub, subLogits, redirects, hasNegativeText, ...rest }) => rest),
      };
    }
  } else {
    if (gateScore !== null && gateScore < 0.22) {
      const strongOverride = (top1.fits !== null && top1.fits >= 0.78 && (!denseActive || top1.dense >= 0.58))
        || (hasKorean && denseActive && top1.dense >= 0.65 && (top1.fits === null || top1.fits >= 0.30));
      if (!strongOverride) {
        return { topK: [], gate: Number(gateScore.toFixed(4)), abstained: true, reason: 'abstention-gate', candidates: ranked };
      }
    }
    if (top1.score < 0.35 || (top1.fits !== null && top1.fits < 0.35 && (!denseActive || top1.dense < 0.59))) {
      return { topK: [], gate: gateScore !== null ? Number(gateScore.toFixed(4)) : null, abstained: true, reason: 'abstention-low-confidence', candidates: ranked };
    }
  }

  // Dynamic Score-Cliff Cutoff:
  // - Single-intent: focused 1-6 skills (or up to topK if smaller)
  // - Multi-intent: broader 4-10 skills ensuring every detected clause keeps its top verified winner
  const targetMax = isMultiIntent ? Math.min(Math.max(topK, 6), 10) : Math.min(topK, 6);
  const kept = [];
  const keptNames = new Set();

  if (rerankActive) {
    const absFloor = 0.35;
    const relRatio = isMultiIntent ? 0.48 : 0.45;
    const logitFloor = isMultiIntent ? -3.0 : -2.4;
    const scoreCut = Math.max(absFloor, top1.score * relRatio);
    const top1Sibs = companionsBySkill?.get(top1.name) || null;
    const top1Logit = top1.rerankLogit ?? -10;

    for (const cand of ranked) {
      if (kept.length >= targetMax) break;
      if (cand.vetoed) continue;
      const candLogit = cand.rerankLogit ?? -10;
      const isCompanion = Boolean(top1Sibs?.has(cand.name));
      const hasStrongClause = isMultiIntent && Array.isArray(cand.subLogits)
        && cand.subLogits.some(sl => sl !== null && sl >= -2.5);
      // Relative logit cliff: keep complementary #2/#3 skills cleanly while pruning distant tail noise.
      const minDeferred = isMultiIntent ? 2 : 1;
      const logitCliffFail = kept.length >= minDeferred
        && !isCompanion && !hasStrongClause
        && top1Logit >= 0.0
        && (top1Logit - candLogit) > (isMultiIntent ? 4.4 : 4.2)
        && candLogit < -1.8;
      if (logitCliffFail) continue;
      const logitOk = candLogit >= logitFloor
        || (hasStrongClause && candLogit >= -4.2)
        || (denseActive && cand.dense >= 0.62 && candLogit >= -4.8);
      if (cand.score >= scoreCut && logitOk) {
        kept.push(cand);
        keptNames.add(cand.name);
      }
    }

    // Multi-intent clause coverage guarantee (requires solid clause signal so noisy skills never enter)
    if (isMultiIntent && kept.length < targetMax) {
      for (let ci = 0; ci < subQueries.length; ci++) {
        const alreadyCovered = kept.some(k =>
          k.clauseOwner === ci
          || ((k.subLogits?.[ci] ?? -10) >= -2.2)
          || ((k.denseBySub?.[ci] || 0) >= 0.60)
        );
        if (alreadyCovered) continue;
        const clauseBest = ranked
          .filter(r => !keptNames.has(r.name) && !r.vetoed && (
            ((r.subLogits?.[ci] ?? -10) >= -2.8 && (r.rerankLogit ?? -10) >= -4.6)
            || (r.clauseOwner === ci && (r.denseBySub?.[ci] || 0) >= 0.58 && (r.rerankLogit ?? -10) >= -4.2)
          ))
          .sort((a, b) => (b.subLogits?.[ci] ?? b.rerankLogit ?? -10) - (a.subLogits?.[ci] ?? a.rerankLogit ?? -10))[0];
        if (clauseBest) {
          kept.push({ ...clauseBest, clausePromoted: ci });
          keptNames.add(clauseBest.name);
          if (kept.length >= targetMax) break;
        }
      }
    }

    // Companion promotion ONLY for complementary relationship modes
    if (kept.length > 0 && kept.length < targetMax && companionsBySkill?.size) {
      const primaries = kept.slice(0, isMultiIntent ? 3 : 2);
      for (const p of primaries) {
        const sibs = companionsBySkill.get(p.name);
        if (!sibs) continue;
        for (const cand of ranked) {
          if (kept.length >= targetMax) break;
          if (keptNames.has(cand.name) || cand.vetoed || !sibs.has(cand.name)) continue;
          if ((cand.rerankLogit ?? -10) >= -3.8 && (!denseActive || cand.dense >= 0.52)) {
            kept.push({ ...cand, companionOf: p.name });
            keptNames.add(cand.name);
          }
        }
      }
    }
  } else {
    const absFloor = isMultiIntent ? 0.29 : 0.38;
    const relRatio = isMultiIntent ? 0.48 : 0.64;
    const fitsFloor = isMultiIntent ? 0.25 : 0.36;
    const scoreCut = Math.max(absFloor, top1.score * relRatio);

    for (const cand of ranked) {
      if (kept.length >= targetMax) break;
      if (cand.vetoed && (cand.fits === null || cand.fits < 0.88)) continue;
      const denseRescue = denseActive && cand.dense >= (hasKorean ? 0.58 : 0.64) && cand.fits >= (hasKorean ? 0.20 : 0.28);
      const fitsOk = cand.fits === null ? true : (cand.fits >= fitsFloor || denseRescue);
      if (cand.score >= scoreCut && fitsOk) {
        kept.push(cand);
        keptNames.add(cand.name);
      }
    }

    if (isMultiIntent && kept.length < targetMax) {
      for (let ci = 0; ci < subQueries.length; ci++) {
        const alreadyCovered = kept.some(k => k.clauseOwner === ci || ((k.denseBySub?.[ci] || 0) >= 0.58));
        if (alreadyCovered) continue;
        const clauseBest = ranked
          .filter(r => !keptNames.has(r.name) && !r.vetoed && ((r.denseBySub?.[ci] || 0) >= 0.52 || r.clauseOwner === ci))
          .sort((a, b) => ((b.denseBySub?.[ci] || 0) + (b.fits ?? 0.5) * 0.4) - ((a.denseBySub?.[ci] || 0) + (a.fits ?? 0.5) * 0.4))[0];
        if (clauseBest && (clauseBest.fits === null || clauseBest.fits >= 0.22)) {
          kept.push({ ...clauseBest, clausePromoted: ci });
          keptNames.add(clauseBest.name);
          if (kept.length >= targetMax) break;
        }
      }
    }

    if (kept.length > 0 && kept.length < targetMax && companionsBySkill?.size) {
      const primaries = kept.slice(0, isMultiIntent ? 3 : 2);
      for (const p of primaries) {
        const sibs = companionsBySkill.get(p.name);
        if (!sibs) continue;
        for (const cand of ranked) {
          if (kept.length >= targetMax) break;
          if (keptNames.has(cand.name) || cand.vetoed || !sibs.has(cand.name)) continue;
          const sibOk = cand.fits !== null
            ? (cand.fits >= 0.48 && (!denseActive || cand.dense >= 0.50))
            : (denseActive && cand.dense >= 0.55);
          if (sibOk) {
            kept.push({ ...cand, companionOf: p.name });
            keptNames.add(cand.name);
          }
        }
      }
    }
  }

  // Honest abstention: NEVER force top1 when no candidate clears calibrated cutoffs!
  const cleanTopK = kept.map(({ denseBySub, subLogits, redirects, hasNegativeText, ...rest }) => rest);

  return {
    topK: cleanTopK,
    gate: rerankActive ? top1.rerank : (gateScore !== null ? Number(gateScore.toFixed(4)) : null),
    abstained: cleanTopK.length === 0,
    reason: cleanTopK.length ? (isMultiIntent ? 'ok-multi-intent' : 'ok-single-intent') : 'abstention-filtered',
    stage2Mode: rerankActive ? 'bge-reranker-v2-m3' : (qevAnswers ? 'qev-0.8b' : 'stage1-only'),
    isMultiIntent,
    subQueries,
    stage1Stats: stats,
    candidates: ranked.map(({ denseBySub, subLogits, redirects, hasNegativeText, ...rest }) => rest),
  };
}

/**
 * Format 2-stage deferred advisory list (user decision 2.a):
 * Compact name + score + 1-line fit reason + path, NO full SKILL.md bodies injected upfront!
 */
export function formatDeferredAdvisoryContext(topK, { header = '[Jev route-skills] (advisory — load SKILL.toon/SKILL.md on demand)' } = {}) {
  if (!Array.isArray(topK) || topK.length === 0) return '';
  const lines = [header];
  for (const s of topK) {
    const scoreStr = typeof s.score === 'number' ? s.score.toFixed(2) : (typeof s.fits === 'number' ? s.fits.toFixed(2) : '');
    const tag = scoreStr ? ` (${scoreStr})` : '';
    const why = s.reason ? ` — ${s.reason}` : '';
    const ref = s.toonPath || s.path || '';
    lines.push(`- ${s.name}${tag}${why}${ref ? ` [${ref}]` : ''}`);
  }
  return lines.join('\n');
}
