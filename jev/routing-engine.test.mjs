import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  buildCalibratedStage2Questions,
  buildRuntimeCorpusMeta,
  compactTextForTokenBudget,
  decomposeIntents,
  detectConversationalAbstention,
  embedTexts,
  estimateTokens,
  extractExplicitNegations,
  finalizeDynamicSelection,
  formatDeferredAdvisoryContext,
  matchesFunctionalPolarityVeto,
  rerankLogitToProb,
  rerankWithCrossEncoder,
  retrieveHybridShortlist,
  scoreLexicalBoundaryAware,
  tokenizeClean,
} from './routing-engine.mjs';
import {
  computeCorpusStatsAndAnchors,
  splitBoundaryDescription,
} from '../scripts/build-skill-routing-index.mjs';
import { stripWrapperEchoes } from './jev-plugin.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = join(HERE, '..');
const CATALOG = JSON.parse(readFileSync(join(REPO_ROOT, '.agent-skills', 'skills.json'), 'utf8'));

test('splitBoundaryDescription separates positive purpose from negative route-out clauses and redirects', () => {
  const valid = new Set(['hwp', 'rhwp-edit', 'playwriter', 'browser-harness', 'log-analysis', 'game-build-log-triage']);

  const hwp = splitBoundaryDescription(
    'Use kordoc for agent-native HWP/HWPX parsing and JSON extraction (read/convert only — for binary editing use rhwp-edit).',
    'hwp',
    valid,
  );
  assert.match(hwp.positiveText, /kordoc/);
  assert.doesNotMatch(hwp.positiveText, /rhwp-edit/);
  assert.match(hwp.negativeText, /rhwp-edit/);
  assert.deepEqual(hwp.redirects[0]?.targets, ['rhwp-edit']);

  const pw = splitBoundaryDescription(
    'Reuse an already-open logged-in Chrome tab session. Route repeatable fresh-browser or CI-style checks to browser-harness instead.',
    'playwriter',
    valid,
  );
  assert.match(pw.positiveText, /already-open/);
  assert.doesNotMatch(pw.positiveText, /browser-harness/);
  assert.match(pw.negativeText, /browser-harness/);
  assert.deepEqual(pw.redirects[0]?.targets, ['browser-harness']);

  const posLead = splitBoundaryDescription(
    'Route observability work into one monitoring brief. Route engine-specific Unity logs to game-build-log-triage.',
    'log-analysis',
    valid,
  );
  assert.match(posLead.positiveText, /Route observability work/);
  assert.match(posLead.negativeText, /game-build-log-triage/);
});

test('detectConversationalAbstention catches choice replies, ok, and greetings without blocking real tasks via auto-derived anchors', () => {
  const known = new Set(['okf', 'brainstorm-okrs', 'blender-skills', 'react-best-practices']);
  const anchors = new Set(['react', 'blender', 'okf', '리깅', '번들', '웨이트']);

  for (const chat of [
    '1.c, 2.a, 3. 2~3초 ok, 응 허용 4. 아니 그건 말고',
    '1. c, 2. a, 3. a',
    'ok',
    '응 그렇게 진행해줘',
    '고마워, 잘 됐어!',
    '계속 진행해',
    '좋아, 2번 옵션으로 가자',
    '아니 그거 말고 첫 번째 걸로 해줘',
    '첫 번째',
    '두 번째로 진행해줘',
    'Thanks, looks good to me!',
    'hello there',
    '잠깐만, 방금 말한 거 다시 설명해줄래?',
    'Sounds great, let\'s do option B.',
  ]) {
    const res = detectConversationalAbstention(chat, known, anchors);
    assert.equal(res.abstain, true, `expected abstention for: ${chat}`);
  }

  for (const real of [
    '블렌더에서 캐릭터 리깅하고 웨이트 페인팅 자동화하는 방법 알려줘',
    'Audit React component re-render waterfalls in Next.js',
    'Create an okf bundle for this docs repo',
    '1.c 말고 react-best-practices 적용해서 번들 최적화해줘',
    // KO-09 regression: Korean ordinal modifying a noun inside a real multi-token request must NOT abstain
    '서버 에러 로그랑 컨테이너 스택트레이스 분석해서 첫 번째 근본 원인 찾아줘',
  ]) {
    const res = detectConversationalAbstention(real, known, anchors);
    assert.equal(res.abstain, false, `must not abstain for real task: ${real}`);
  }
});

test('scoreLexicalBoundaryAware uses corpus IDF weights and eliminates the unanchored "ok" substring false-positive bug', () => {
  const okf = {
    name: 'okf',
    category: 'knowledge',
    subcategory: 'bundles',
    tags: ['okf', 'knowledge'],
    positiveText: 'Create and validate Open Knowledge Format bundles.',
  };
  const okr = {
    name: 'brainstorm-okrs',
    category: 'product',
    subcategory: 'strategy',
    tags: ['okr'],
    positiveText: 'Brainstorm quarterly OKRs and measurable key results.',
  };
  const corpusMeta = {
    avgDocLen: 12,
    medianIdf: 2.0,
    idf: { okf: 5.5, okr: 5.0, bundles: 3.5, agent: 0.6 },
  };
  const toks = tokenizeClean('1.c, 2.a, 3. 2~3초 ok, 응 허용');
  assert.equal(scoreLexicalBoundaryAware(toks, okf, corpusMeta), 0);
  assert.equal(scoreLexicalBoundaryAware(toks, okr, corpusMeta), 0);
  assert.equal(scoreLexicalBoundaryAware(tokenizeClean('ok'), okf, corpusMeta), 0);
  assert.equal(scoreLexicalBoundaryAware(tokenizeClean('ok'), okr, corpusMeta), 0);

  // High-IDF specific term should outscore generic low-IDF term
  const rareHit = scoreLexicalBoundaryAware(['bundles'], okf, corpusMeta);
  const genericEntry = { name: 'agent-helper', category: 'ai', subcategory: 'general', tags: ['agent'], positiveText: 'General agent helper' };
  const commonHit = scoreLexicalBoundaryAware(['agent'], genericEntry, corpusMeta);
  assert.ok(rareHit > commonHit, `rare high-IDF hit (${rareHit}) must exceed common low-IDF hit (${commonHit})`);
});

test('decomposeIntents splits compound tasks using auto-derived anchors and filters out negation tails', () => {
  const anchors = new Set(['react', 'nextjs', 'e2e', '딥리서치', '리서치', '깃푸시', '테스트', '성능']);
  const mi = decomposeIntents('React/Next.js 대시보드 렌더링 성능 최적화하고, 새로운 깨끗한 브라우저로 E2E 테스트 자동화까지 붙여줘', anchors);
  assert.equal(mi.length, 2);

  const singleWithNeg = decomposeIntents('Build a playable 3D browser action game with Three.js combat, not Unity', anchors);
  assert.equal(singleWithNeg.length, 0);

  const negs = extractExplicitNegations('Create a blue-green rollout strategy (not Vercel) without Docker');
  assert.ok(negs.some(n => n.includes('vercel')));
  assert.ok(negs.some(n => n.includes('docker')));

  const clauses = decomposeIntents('subagent 이용해. 추가 리뷰 및 딥리서치하고 개선사항있는지 실측하고 개선해서 깃푸시. 그리고 설치해서 실동작검증까지 진행해', anchors);
  assert.ok(clauses.length >= 4 && clauses.length <= 5, `expected 4..5 clauses, got ${JSON.stringify(clauses)}`);
});

test('tokenizeClean keeps 1-char Korean tech terms and drops particles without emitting hardcoded skill slugs', () => {
  const toks = tokenizeClean('웹과 앱을 배포하고 테스트를 진행');
  assert.ok(toks.includes('웹'), `expected 웹 in ${toks}`);
  assert.ok(toks.includes('앱'), `expected 앱 in ${toks}`);
  assert.ok(toks.includes('배포'), `expected 배포 in ${toks}`);
  assert.ok(toks.includes('테스트'), `expected 테스트 in ${toks}`);
  assert.ok(!toks.includes('은') && !toks.includes('는') && !toks.includes('을') && !toks.includes('를'));
  // Ensure no hardcoded skill-slug leak like 'hwp', 'deep-research', 'git-workflow'
  const koToks = tokenizeClean('한글 폰트 설정해줘');
  assert.ok(!koToks.includes('hwp'), `must not emit hardcoded 'hwp' skill slug for 한글: ${koToks}`);
});

test('matchesFunctionalPolarityVeto uses generic capabilities and uniform category-centroid isolation', () => {
  const readOnlySkill = {
    name: 'doc-parser-a',
    category: 'document-processing',
    capabilities: { readOnly: true, paidCloud: false },
    positiveText: 'Agent-native document parsing and JSON extraction.',
    negativeText: 'read/convert only',
  };
  assert.equal(matchesFunctionalPolarityVeto('파일 본문을 직접 편집하고 텍스트 치환해줘', readOnlySkill).hardVeto, true);
  assert.equal(matchesFunctionalPolarityVeto('문서를 Markdown으로 변환해서 읽어줘', readOnlySkill).hardVeto, false);

  const anyOffCategorySkill = {
    name: 'arbitrary-domain-tool',
    category: 'game',
    positiveText: 'Engine log triage helper.',
    negativeText: '',
  };
  assert.equal(matchesFunctionalPolarityVeto('Analyze web server error logs', anyOffCategorySkill, { categoryGap: 0.20, hasStrongLexical: false }).hardVeto, true);
  assert.equal(matchesFunctionalPolarityVeto('Analyze web server error logs', anyOffCategorySkill, { categoryGap: 0.02, hasStrongLexical: false }).hardVeto, false);
  // Strong direct lexical match shields from off-category centroid penalty
  assert.equal(matchesFunctionalPolarityVeto('Analyze game-build-log-triage output', anyOffCategorySkill, { categoryGap: 0.20, hasStrongLexical: true }).hardVeto, false);
});

test('finalizeDynamicSelection enforces veto exclusion, calibrated honest abstention (no forced top1), and mutual vs one-way redirects', () => {
  const mkCand = (name, dense, redirects = [], hasNegativeText = false) => ({
    entry: {
      name,
      category: 'development',
      subcategory: 'ops',
      path: `${name}/SKILL.md`,
      positiveText: `Skill ${name}`,
      negativeText: hasNegativeText ? 'redirect clause' : '',
      redirects,
    },
    skill: { description: `Skill ${name}` },
    denseScore: dense,
    lexScore: 2.0,
    rrf: 0.02,
    vetoPenalty: 0,
    explicitNegated: false,
    semanticNegVeto: false,
    functionalVeto: false,
    clauseOwner: -1,
    denseBySub: [dense],
  });

  const mutualStage1 = {
    candidates: [
      mkCand('log-analysis', 0.72, [{ targets: ['monitoring-observability'] }], true),
      mkCand('monitoring-observability', 0.68, [{ targets: ['log-analysis'] }], true),
      mkCand('noise-skill', 0.42, [], false),
    ],
    denseActive: true,
    isMultiIntent: false,
    hasKorean: true,
    subQueries: [],
    companionsBySkill: new Map(),
    stats: { maxDense: 0.72, denseGap: 0.12, maxLex: 3.0 },
  };
  const mkRerank = (entries) => ({
    byName: new Map(entries.map(([name, raw]) => [name, { bestLogit: raw, prob: rerankLogitToProb(raw), fullLogit: raw, subLogits: [] }])),
    rerankMs: 90,
  });

  const mutualOut = finalizeDynamicSelection({
    stage1: mutualStage1,
    rerankScores: mkRerank([['log-analysis', 2.4], ['monitoring-observability', -0.4], ['noise-skill', -7.5]]),
    topK: 10,
  });
  assert.deepEqual(mutualOut.topK.map(s => s.name), ['log-analysis', 'monitoring-observability']);

  // One-way redirect vetoes superseded peer
  const oneWayOut = finalizeDynamicSelection({
    stage1: {
      ...mutualStage1,
      candidates: [
        mkCand('modern-tool', 0.74, [], false),
        mkCand('legacy-tool', 0.56, [{ targets: ['modern-tool'] }], true),
      ],
    },
    rerankScores: mkRerank([['modern-tool', 2.2], ['legacy-tool', -2.4]]),
    topK: 10,
  });
  assert.deepEqual(oneWayOut.topK.map(s => s.name), ['modern-tool']);

  // Honest abstention: NO forced top1 when weak candidate clears pre-check but fails absFloor/logitFloor
  const weakStage1 = {
    ...mutualStage1,
    candidates: [mkCand('weak-hub-skill', 0.49)],
  };
  weakStage1.candidates[0].lexScore = 0.2;
  weakStage1.candidates[0].rrf = 0.004;
  const weakOut = finalizeDynamicSelection({
    stage1: weakStage1,
    rerankScores: mkRerank([['weak-hub-skill', -4.3]]),
    topK: 10,
  });
  assert.equal(weakOut.abstained, true);
  assert.deepEqual(weakOut.topK, []);

  const note = formatDeferredAdvisoryContext(mutualOut.topK);
  assert.match(note, /log-analysis/);
  assert.match(note, /SKILL\.toon|SKILL\.md/);
});

test('rerankWithCrossEncoder degrades gracefully to null when endpoint is unreachable', async () => {
  const stage1 = {
    candidates: [
      {
        entry: { name: 'git-workflow', category: 'development', subcategory: 'git', positiveText: 'Git branch and PR workflow' },
        skill: { description: 'Git workflow' },
        denseScore: 0.7,
        lexScore: 2,
        rrf: 0.02,
      },
    ],
    hasKorean: false,
    isMultiIntent: false,
    subQueries: [],
  };
  const res = await rerankWithCrossEncoder('git push', stage1, {
    endpoint: 'http://127.0.0.1:1/v1/rerank',
    timeoutMs: 150,
  });
  assert.equal(res, null);
});

test('GUARD: zero hardcoded catalog skill names in routing logic, glossaries, or KO expansions', () => {
  const allowlist = new Set(['find-skills', 'pg-jev', 'computer-use', 'context7', 'skill-creator']);
  const skillNames = CATALOG.skills.map(s => s.name).filter(n => !allowlist.has(n));
  const filesToAudit = [
    join(HERE, 'routing-engine.mjs'),
    join(REPO_ROOT, 'scripts', 'build-skill-routing-index.mjs'),
  ];

  // Strip JS comments and test strictly that no skillName is compared directly (`=== 'name'`, `=== "name"`) or mapped as a literal KO->skill-slug target
  for (const fp of filesToAudit) {
    const src = readFileSync(fp, 'utf8')
      .replace(/\/\*[\s\S]*?\*\//g, '')
      .replace(/\/\/[^\n]*/g, '');
    for (const name of skillNames) {
      const quoted = new RegExp(`['"\`]${name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}['"\`]`);
      assert.equal(
        quoted.test(src),
        false,
        `Hardcoded catalog skill name '${name}' found in ${fp}`,
      );
    }
  }

  // Also ensure jev-harness.mjs has no hardcoded 'hwp' skill-slug in KO_EN_TECH_TERMS
  const harnessSrc = readFileSync(join(HERE, 'jev-harness.mjs'), 'utf8');
  assert.doesNotMatch(harnessSrc, /'한글':\s*\[[^\]]*'hwp'/);
});

test('CATALOG COVERAGE: all 542 catalog skills produce valid BM25 tokens and auto-derived Stage-0 anchors', () => {
  assert.ok(CATALOG.skills.length >= 542, `expected >= 542 catalog skills, got ${CATALOG.skills.length}`);
  const { bm25, anchorTerms } = computeCorpusStatsAndAnchors(CATALOG.skills.map(s => ({
    ...s,
    positiveText: splitBoundaryDescription(s.description || '', s.name, new Set()).positiveText,
  })));
  const anchorSet = new Set(anchorTerms);
  let anchorCovered = 0;
  for (const s of CATALOG.skills) {
    const toks = tokenizeClean(`${s.name} ${s.description || ''} ${(s.tags || []).join(' ')}`);
    assert.ok(toks.length > 0, `skill ${s.name} yielded 0 positive tokens`);
    if (toks.some(t => anchorSet.has(t))) anchorCovered++;
  }
  assert.ok(anchorCovered / CATALOG.skills.length >= 0.98, `expected >=98% anchor coverage across all 542 skills, got ${anchorCovered}/${CATALOG.skills.length}`);
  assert.ok(Object.keys(bm25.idf).length > 1000, 'corpus IDF must cover full vocabulary');
});

test('ANTI-LOOP & DIVERSITY: unrelated prompts span diverse skills without repetition and stripWrapperEchoes blocks prompt echo lock-in', async () => {
  const samplePrompts = [
    'Use kordoc to convert HWPX files to markdown',
    'Build deterministic C++ binary reverse engineering skill checks',
    'Configure Supabase PostgreSQL RLS policies and schema migrations',
    'Optimize Three.js PBR shaders and draw calls in WebGL',
    'Run statistical shell command benchmarks with hyperfine warmup runs',
    'Set up LangGraph human-in-the-loop checkpoints and Send branching',
    'Audit OAuth and CSRF security vulnerabilities in an API gateway',
    'Search Korean patents and utility models in KIPRIS Open API',
    'Build an interactive TypeScript Clean Architecture diagram with likec4',
    'Profile Unity WebGL bundle size and browser memory stutter',
    'Create structured PydanticAI schema outputs with deterministic validation',
    'Design an editorial parchment financial ledger interface with SVG rules',
  ];

  const winnerCounts = new Map();
  for (const p of samplePrompts) {
    const s1 = await retrieveHybridShortlist(p, CATALOG.skills, { indexPath: '/nonexistent-index.json', disableDense: true });
    assert.equal(s1.abstained, false, `must not abstain on real prompt: ${p}`);
    assert.ok(s1.candidates.length > 0, `expected candidates for: ${p}`);
    const topName = s1.candidates[0].entry.name;
    winnerCounts.set(topName, (winnerCounts.get(topName) || 0) + 1);
  }
  const maxFreq = Math.max(...winnerCounts.values());
  assert.ok(maxFreq <= 2, `repetitive skill loop detected: max frequency ${maxFreq}/${samplePrompts.length} (${JSON.stringify([...winnerCounts.entries()])})`);

  // Wrapper echo stripping prevents injected Jev output from re-triggering itself
  const echoed = `[Jev route-skills] (advisory) suggested skills: hwp, git-workflow\nLoad SKILL.toon/SKILL.md on demand:\n- hwp (0.85) — Parse HWP\n### Skill: hwp\nSource: /tmp/hwp/SKILL.md\nBody text\n\nConfigure Supabase PostgreSQL RLS policies`;
  const cleaned = stripWrapperEchoes(echoed);
  assert.doesNotMatch(cleaned, /\bhwp\b|git-workflow|\[Jev route-skills\]/);
  assert.match(cleaned, /Configure Supabase PostgreSQL RLS policies/);
});

test('STAGE-2B WIRE VISIBILITY: buildCalibratedStage2Questions emits purpose and not_for_exclusions per candidate', () => {
  const qs = buildCalibratedStage2Questions('Edit a binary file with custom tables', [
    {
      entry: {
        name: 'tool-reader',
        category: 'docs',
        subcategory: 'hwp',
        positiveText: 'Parse documents into JSON.',
        negativeText: 'read/convert only — do not use for editing',
        tags: ['parser', 'json'],
      },
      skill: { description: 'Parse documents into JSON.' },
    },
  ]);
  assert.ok(qs['gate::prose_suffices']);
  assert.ok(qs['fits::tool-reader']);
  assert.equal(qs['fits::tool-reader'].state.candidate.purpose, 'Parse documents into JSON.');
  assert.match(qs['fits::tool-reader'].state.candidate.not_for_exclusions, /do not use for editing/);
});

test('COMPANION & CORPUS FALLBACK: buildRuntimeCorpusMeta derives IDF cleanly when offline index absent', () => {
  const meta = buildRuntimeCorpusMeta(CATALOG.skills);
  assert.ok(meta.anchorTerms.size > 500);
  assert.ok(meta.bm25.medianIdf > 0);
  assert.ok(meta.bm25.idf['likec4'] > meta.bm25.idf['agent']);
});

test('compactTextForTokenBudget preserves short prompts and keeps head+tail within budget for EN and KO', () => {
  assert.equal(compactTextForTokenBudget('short  query', 64), 'short query');

  const longEn = `HEAD_MARKER ${'workflow audit reliability check '.repeat(120)} TAIL_MARKER`;
  const compactedEn = compactTextForTokenBudget(longEn, 120);
  assert.ok(estimateTokens(compactedEn) <= 120, `EN exceeded budget: ${estimateTokens(compactedEn)}`);
  assert.match(compactedEn, /^HEAD_MARKER/);
  assert.match(compactedEn, /TAIL_MARKER$/);
  assert.match(compactedEn, / \.\.\. /);

  const longKo = `시작표지 ${'한글워크플로우검증및성능개선작업'.repeat(60)} 끝표지`;
  const compactedKo = compactTextForTokenBudget(longKo, 120);
  assert.ok(estimateTokens(compactedKo) <= 120, `KO exceeded budget: ${estimateTokens(compactedKo)}`);
  assert.match(compactedKo, /^시작표지/);
  assert.match(compactedKo, /끝표지$/);
  assert.match(compactedKo, / \.\.\. /);
});

test('rerankWithCrossEncoder compacts and retries once on HTTP 400 exceed_context_size_error', async () => {
  const { createServer } = await import('node:http');
  const seenLengths = [];
  const server = createServer((req, res) => {
    let raw = '';
    req.on('data', chunk => { raw += chunk; });
    req.on('end', () => {
      const body = JSON.parse(raw);
      seenLengths.push(body.query.length);
      if (body.query.length > 300) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({
          error: { code: 400, message: 'input (1039 tokens) is larger than the max context size (512 tokens).', type: 'exceed_context_size_error', n_ctx: 512 },
        }));
        return;
      }
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({
        results: body.documents.map((_d, idx) => ({ index: idx, relevance_score: idx === 0 ? 1.8 : -1.2 })),
      }));
    });
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  try {
    const port = server.address().port;
    const stage1 = {
      candidates: [
        { entry: { name: 'alpha', category: 'dev', subcategory: 'core', positiveText: 'Alpha tool' }, skill: { description: 'Alpha tool' }, denseScore: 0.7, lexScore: 2, rrf: 0.02 },
        { entry: { name: 'beta', category: 'dev', subcategory: 'core', positiveText: 'Beta tool' }, skill: { description: 'Beta tool' }, denseScore: 0.6, lexScore: 1, rrf: 0.01 },
      ],
      hasKorean: false,
      isMultiIntent: false,
      subQueries: [],
    };
    const longTask = `HEAD ${'audit reliability '.repeat(140)} TAIL`;
    const result = await rerankWithCrossEncoder(longTask, stage1, {
      endpoint: `http://127.0.0.1:${port}/v1/rerank`,
      timeoutMs: 2000,
    });
    assert.ok(result, 'expected rerank result after compacted retry');
    assert.equal(seenLengths.length, 2, `expected initial call + 1 retry, got ${JSON.stringify(seenLengths)}`);
    assert.ok(seenLengths[1] < seenLengths[0] && seenLengths[1] <= 300, `retry was not compacted: ${JSON.stringify(seenLengths)}`);
    assert.equal(result.byName.get('alpha').bestLogit, 1.8);
    assert.equal(result.byName.get('beta').bestLogit, -1.2);
  } finally {
    await new Promise(resolve => server.close(resolve));
  }
});

test('embedTexts retries once with compacted inputs on HTTP 400 exceed_context_size_error', async () => {
  const { createServer } = await import('node:http');
  const seenLengths = [];
  const server = createServer((req, res) => {
    let raw = '';
    req.on('data', chunk => { raw += chunk; });
    req.on('end', () => {
      const body = JSON.parse(raw);
      const maxLen = Math.max(...body.input.map(s => s.length));
      seenLengths.push(maxLen);
      if (maxLen > 5000) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({
          error: { code: 400, message: 'input exceeds max context size', type: 'exceed_context_size_error' },
        }));
        return;
      }
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({
        data: body.input.map((_t, i) => ({ index: i, embedding: [3, 4] })),
      }));
    });
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  try {
    const port = server.address().port;
    const veryLong = `START ${'x'.repeat(15000)} END`;
    const vecs = await embedTexts([veryLong], {
      endpoint: `http://127.0.0.1:${port}/v1/embeddings`,
      timeoutMs: 2000,
    });
    assert.ok(Array.isArray(vecs) && vecs.length === 1);
    assert.equal(seenLengths.length, 2, `expected 1 retry, got ${JSON.stringify(seenLengths)}`);
    assert.ok(seenLengths[1] <= 5000, `retry was not compacted: ${JSON.stringify(seenLengths)}`);
    assert.ok(Math.abs(vecs[0][0] - 0.6) < 1e-5 && Math.abs(vecs[0][1] - 0.8) < 1e-5);
  } finally {
    await new Promise(resolve => server.close(resolve));
  }
});
