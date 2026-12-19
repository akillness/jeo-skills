import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { fileURLToPath } from 'node:url';
const execFileAsync = promisify(execFile);
import {
  attestationEligible,
  choice,
  describeBackend,
  driverGeminiDecision,
  noul,
} from './jev-harness.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const HARNESS = join(HERE, 'jev-harness.mjs');

async function withMockServer(handler, fn) {
  const requests = [];
  const server = http.createServer(async (req, res) => {
    let raw = '';
    for await (const chunk of req) raw += chunk;
    const body = raw ? JSON.parse(raw) : null;
    requests.push({ method: req.method, url: req.url, headers: req.headers, body });
    const out = await handler({ req, body, requests });
    res.writeHead(out.status ?? 200, { 'Content-Type': 'application/json', ...(out.headers || {}) });
    res.end(JSON.stringify(out.body));
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const { port } = server.address();
  const baseUrl = `http://127.0.0.1:${port}`;
  try {
    return await fn({ baseUrl, requests });
  } finally {
    await new Promise(resolve => server.close(resolve));
  }
}

function makeTempProfileHome(files) {
  const home = mkdtempSync(join(tmpdir(), 'jev-gemini-dec-'));
  const profileDir = join(home, '.agents', 'jev', 'profiles');
  mkdirSync(profileDir, { recursive: true });
  for (const [name, content] of Object.entries(files)) {
    writeFileSync(join(profileDir, name), content, { mode: 0o600 });
  }
  return home;
}

test('driverGeminiDecision sends official Decisions API wire format and parses choice + noul answers', async () => {
  await withMockServer(
    () => ({
      body: {
        modelVersion: 'gemini-decision-2',
        answers: {
          is_damaged: { type: 'noul', noul: 0.94, confidence: 0.94 },
          queue: {
            type: 'choice',
            probabilities: { billing: 0.08, replacements: 0.92 },
            confidence: 0.91,
          },
        },
        usage: {
          total_tokens: 124,
          total_input_tokens: 124,
          total_output_tokens: 0,
        },
      },
    }),
    async ({ baseUrl, requests }) => {
      const backend = {
        kind: 'systemone',
        driver: 'gemini-decision',
        endpoint: `${baseUrl}/v1beta/decisions`,
        model: 'gemini-decision-2',
        apiKey: 'test-gemini-key-123',
        choiceCap: 255,
      };
      const questions = {
        is_damaged: noul('Did the item arrive damaged?'),
        queue: choice('Which team should handle this?', {
          billing: 'Payment or invoice questions',
          replacements: null,
        }),
      };
      const result = await driverGeminiDecision(backend, { message: 'Mug arrived cracked' }, questions, 5000);

      assert.equal(requests.length, 1);
      assert.equal(requests[0].url, '/v1beta/decisions');
      assert.equal(requests[0].headers['x-goog-api-key'], 'test-gemini-key-123');
      assert.equal(requests[0].headers.authorization, undefined);
      assert.equal(requests[0].body.model, 'gemini-decision-2');
      assert.deepEqual(requests[0].body.input, [{ type: 'text', text: '{"message":"Mug arrived cracked"}' }]);
      // Null criteria values are coerced to option label strings for Gemini Decisions API compatibility.
      assert.equal(requests[0].body.questions.queue.criteria.billing, 'Payment or invoice questions');
      assert.equal(requests[0].body.questions.queue.criteria.replacements, 'replacements');
      assert.deepEqual(requests[0].body.questions.is_damaged, {
        type: 'noul',
        instructions: 'Did the item arrive damaged?',
      });

      assert.equal(result.model, 'gemini-decision-2');
      assert.equal(result.answers.is_damaged.answer, 'yes');
      assert.equal(result.answers.is_damaged.probability, 0.94);
      assert.equal(result.answers.queue.choice, 'replacements');
      assert.equal(result.answers.queue.confidence, 0.91);
      assert.equal(result.usage.input_tokens, 124);
      assert.equal(result.usage.output_tokens, 0);
      assert.equal(result.usage.total_tokens, 124);
    },
  );
});

test('driverGeminiDecision requires API key for official generativelanguage.googleapis.com endpoint', async () => {
  await assert.rejects(
    driverGeminiDecision(
      {
        kind: 'systemone',
        driver: 'gemini-decision',
        endpoint: 'https://generativelanguage.googleapis.com/v1beta/decisions',
        model: 'gemini-decision-2',
        apiKey: null,
        choiceCap: 255,
      },
      'state',
      { q1: noul('Proceed?') },
      5000,
    ),
    /Missing JEV_SYSTEMONE_API_KEY/,
  );
});

test('driverGeminiDecision rejects malformed probabilities and excess choiceCap options', async () => {
  await assert.rejects(
    driverGeminiDecision(
      {
        kind: 'systemone',
        driver: 'gemini-decision',
        endpoint: 'http://127.0.0.1:9999/v1beta/decisions',
        model: 'gemini-decision-2',
        apiKey: 'k',
        choiceCap: 2,
      },
      'state',
      { q1: choice('Pick one', ['a', 'b', 'c']) },
      5000,
    ),
    /accepts 2\.\.2/,
  );

  await withMockServer(
    () => ({
      body: {
        model: 'gemini-decision-2',
        answers: {
          q1: { type: 'choice', probabilities: { a: 0.2, b: 0.2 } },
        },
      },
    }),
    async ({ baseUrl }) => {
      await assert.rejects(
        driverGeminiDecision(
          {
            kind: 'systemone',
            driver: 'gemini-decision',
            endpoint: `${baseUrl}/v1beta/decisions`,
            model: 'gemini-decision-2',
            apiKey: 'k',
            choiceCap: 255,
          },
          'state',
          { q1: choice('Pick one', ['a', 'b']) },
          5000,
        ),
        /probabilities must sum to 1/,
      );
    },
  );
});

test('gemini-decision is attestable and supports validated permit alongside preserved TypeSafe api backend', async () => {
  assert.equal(attestationEligible({ driver: 'gemini-decision' }), true);
  assert.equal(attestationEligible({ driver: 'typesafe' }), true);
  // Default api backend remains TypeSafe AI API.
  const apiBackend = describeBackend('api');
  assert.equal(apiBackend.driver, 'typesafe');
  assert.equal(apiBackend.endpoint, 'https://api.typesafe.ai/v1/systemone');
  assert.equal(apiBackend.model, 'jev-latest');

  await withMockServer(
    ({ req, body }) => {
      if (req.method === 'GET' && req.url === '/v1beta/models') {
        return { status: 200, body: { models: [{ name: 'models/gemini-decision-2' }, { name: 'models/gemini-decision-1' }] } };
      }
      if (req.method !== 'POST' || !body?.questions) {
        return { status: 404, body: { error: 'not found' } };
      }
      const answers = {};
      for (const id of Object.keys(body.questions)) {
        const unfavorable = id === 'unrelated_changes' || id === 'needs_clarification';
        answers[id] = { type: 'noul', noul: unfavorable ? 0.04 : 0.96, confidence: 0.96 };
      }
      return {
        body: {
          modelVersion: 'gemini-decision-2',
          answers,
          usage: { total_input_tokens: 90, total_output_tokens: 0, total_tokens: 90 },
        },
      };
    },
    async ({ baseUrl, requests }) => {
      const home = makeTempProfileHome({
        'gem.env': 'JEV_ENABLED=true\nJEV_MODE=systemone\n',
        'gem.systemone.env': [
          `JEV_SYSTEMONE_ENDPOINT=${baseUrl}/v1beta/decisions`,
          'JEV_SYSTEMONE_DRIVER=gemini-decision',
          'JEV_SYSTEMONE_MODEL=gemini-decision-2',
          'JEV_SYSTEMONE_API_KEY=test-gem-secret',
          'JEV_SYSTEMONE_VALIDATED_MODEL=gemini-decision-2',
          '',
        ].join('\n'),
        'gem.api.env': [
          'JEV_API_KEY=test-typesafe-secret',
          'JEV_API_ENDPOINT=https://api.typesafe.ai/v1/systemone',
          'JEV_API_MODEL=jev-latest',
          '',
        ].join('\n'),
      });
      try {
        const res = await execFileAsync(
          process.execPath,
          [HARNESS, '--profile', 'gem', 'review', 'Fix typo in docs', '{"tool":"Edit","file":"README.md"}'],
          { env: { ...process.env, HOME: home }, encoding: 'utf8' },
        );
        const out = JSON.parse(res.stdout);
        assert.equal(out.backend.kind, 'systemone');
        assert.equal(out.backend.driver, 'gemini-decision');
        assert.equal(out.backend.model, 'gemini-decision-2');
        assert.equal(out.backend.tier, 'validated');
        assert.equal(out.verdict, 'permit');
        assert.equal(requests.length, 1);
        assert.equal(requests[0].headers['x-goog-api-key'], 'test-gem-secret');

        // Verify TypeSafe AI API profile backend remains cleanly configured in parallel.
        const st = await execFileAsync(
          process.execPath,
          [HARNESS, '--profile', 'gem', 'status'],
          { env: { ...process.env, HOME: home }, encoding: 'utf8' },
        );
        const statusJson = JSON.parse(st.stdout);
        assert.equal(statusJson.ready, true);
        assert.equal(statusJson.backends.api.driver, 'typesafe');
        assert.equal(statusJson.backends.api.configured, true);
        assert.equal(statusJson.backends.systemone.driver, 'gemini-decision');
        assert.equal(statusJson.backends.systemone.ready, true);
        assert.equal(statusJson.backends.systemone.tier, 'validated');
        assert.equal(requests.some(r => r.method === 'GET' && r.url === '/v1beta/models' && r.headers['x-goog-api-key'] === 'test-gem-secret'), true);
      } finally {
        rmSync(home, { recursive: true, force: true });
      }
    },
  );
});

test('run-benchmark --mode gemini-decision fails cleanly when GEMINI_API_KEY is unset and runs against mock endpoint when set', async () => {
  const BENCH = join(HERE, 'routing-eval', 'run-benchmark.mjs');
  const cleanEnv = { ...process.env };
  delete cleanEnv.GEMINI_API_KEY;
  delete cleanEnv.JEV_SYSTEMONE_API_KEY;

  await assert.rejects(
    execFileAsync(process.execPath, [BENCH, '--mode', 'gemini-decision', '--model', 'gemini-decision-2', '--limit', '1'], {
      env: cleanEnv,
      encoding: 'utf8',
    }),
    err => err.code === 1 && /GEMINI_API_KEY/.test(err.stderr) && /export GEMINI_API_KEY=/.test(err.stderr),
  );

  await withMockServer(
    ({ req, body }) => {
      if (req.method !== 'POST' || !body?.questions) return { status: 404, body: { error: 'not found' } };
      const answers = {};
      for (const [id, q] of Object.entries(body.questions)) {
        if (q.type === 'choice') {
          const opts = Object.keys(q.criteria || {});
          const probabilities = Object.fromEntries(opts.map((o, i) => [o, i === 0 ? 1 : 0]));
          answers[id] = { type: 'choice', probabilities, confidence: 0.9 };
        } else {
          answers[id] = { type: 'noul', noul: id.startsWith('gate::') ? 0.1 : 0.85, confidence: 0.85 };
        }
      }
      return {
        body: {
          modelVersion: body.model,
          answers,
          usage: { total_input_tokens: 150, total_output_tokens: 0, total_tokens: 150 },
        },
      };
    },
    async ({ baseUrl, requests }) => {
      const home = makeTempProfileHome({});
      try {
        const res = await execFileAsync(
          process.execPath,
          [BENCH, '--mode', 'gemini-decision', '--model', 'gemini-decision-2', '--endpoint', `${baseUrl}/v1beta/decisions`, '--limit', '2'],
          {
            env: {
              ...cleanEnv,
              HOME: home,
              GEMINI_API_KEY: 'mock-gem-bench-key',
              JEV_RERANK_ENDPOINT: 'http://127.0.0.1:1/v1/rerank',
            },
            encoding: 'utf8',
          },
        );
        assert.match(res.stdout, /gemini-decision\(gemini-decision-2\)/);
        assert.doesNotMatch(res.stdout + res.stderr, /mock-gem-bench-key/);
        assert.ok(requests.length >= 1);
        assert.equal(requests[0].headers['x-goog-api-key'], 'mock-gem-bench-key');
        assert.equal(requests[0].body.model, 'gemini-decision-2');
      } finally {
        rmSync(home, { recursive: true, force: true });
      }
    },
  );
});

test('routeSkills falls back from local qev to systemone/gemini-decision on oversized state or local error', async () => {
  await withMockServer(
    ({ req, body }) => {
      if (req.url === '/v1/systemone') {
        return { status: 503, body: { error: 'local qev overloaded' } };
      }
      if (req.url === '/v1beta/decisions' && body?.questions) {
        const answers = {};
        for (const id of Object.keys(body.questions)) {
          answers[id] = { type: 'noul', noul: id.startsWith('gate::') ? 0.05 : 0.88, confidence: 0.88 };
        }
        return {
          body: {
            modelVersion: 'gemini-decision-2',
            answers,
            usage: { total_input_tokens: 200, total_output_tokens: 0, total_tokens: 200 },
          },
        };
      }
      return { status: 404, body: { error: 'not found' } };
    },
    async ({ baseUrl, requests }) => {
      const home = makeTempProfileHome({
        'hyb.env': [
          'JEV_ENABLED=true',
          'JEV_MODE=local',
          'JEV_ROUTE_SKILLS_BACKEND=local',
          'JEV_ROUTE_SKILLS_FALLBACK=systemone',
          '',
        ].join('\n'),
        'hyb.local.env': [
          'JEV_LOCAL_ENGINE=qev',
          'JEV_LOCAL_MODEL=qev-0.8b-text-Q8_0',
          `JEV_LOCAL_ENDPOINT=${baseUrl}/v1/systemone`,
          'JEV_QEV_MAX_STATE_CHARS=1200',
          '',
        ].join('\n'),
        'hyb.systemone.env': [
          'JEV_SYSTEMONE_DRIVER=gemini-decision',
          'JEV_SYSTEMONE_MODEL=gemini-decision-2',
          `JEV_SYSTEMONE_ENDPOINT=${baseUrl}/v1beta/decisions`,
          'JEV_SYSTEMONE_API_KEY=mock-fallback-secret',
          'JEV_SYSTEMONE_VALIDATED_MODEL=gemini-decision-2',
          '',
        ].join('\n'),
        'hyb-err.env': [
          'JEV_ENABLED=true',
          'JEV_MODE=local',
          'JEV_ROUTE_SKILLS_BACKEND=local',
          'JEV_ROUTE_SKILLS_FALLBACK=systemone',
          '',
        ].join('\n'),
        'hyb-err.local.env': [
          'JEV_LOCAL_ENGINE=qev',
          'JEV_LOCAL_MODEL=qev-0.8b-text-Q8_0',
          `JEV_LOCAL_ENDPOINT=${baseUrl}/v1/systemone`,
          'JEV_QEV_MAX_STATE_CHARS=36000',
          '',
        ].join('\n'),
        'hyb-err.systemone.env': [
          'JEV_SYSTEMONE_DRIVER=gemini-decision',
          'JEV_SYSTEMONE_MODEL=gemini-decision-2',
          `JEV_SYSTEMONE_ENDPOINT=${baseUrl}/v1beta/decisions`,
          'JEV_SYSTEMONE_API_KEY=mock-fallback-secret',
          'JEV_SYSTEMONE_VALIDATED_MODEL=gemini-decision-2',
          '',
        ].join('\n'),
      });
      const catalogPath = join(HERE, '..', '.agent-skills', 'skills.json');
      try {
        // 1) Oversized prompt (>1200 chars for local test config) bypasses local and routes to gemini-decision-2.
        const bigPrompt = `Analyze server error logs and PostgreSQL schema migration strategy. ${'context '.repeat(220)}`;
        const bigRes = await execFileAsync(
          process.execPath,
          [HARNESS, '--profile', 'hyb', 'route-skills', bigPrompt, '--top-k', '3', '--prefilter', 'hybrid'],
          {
            env: {
              ...process.env,
              HOME: home,
              JEV_CATALOG_PATH: catalogPath,
              JEV_DISABLE_RERANKER: '1',
              JEV_NO_CACHE: '1',
              JEV_RERANK_ENDPOINT: 'http://127.0.0.1:1/v1/rerank',
            },
            encoding: 'utf8',
          },
        );
        const bigOut = JSON.parse(bigRes.stdout);
        assert.equal(bigOut.selection.strategy, 'hybrid-v2');
        assert.equal(bigOut.backend.kind, 'systemone');
        assert.equal(bigOut.backend.driver, 'gemini-decision');
        assert.equal(bigOut.backend.model, 'gemini-decision-2');
        assert.deepEqual(bigOut.attempted, ['local', 'systemone']);
        assert.equal(requests.some(r => r.url === '/v1/systemone'), false, 'oversized prompt must skip local qev cleanly');
        assert.equal(requests.some(r => r.url === '/v1beta/decisions'), true);

        // 2) Normal-sized prompt hitting local 503 error falls back to gemini-decision-2 instead of swallowing.
        requests.length = 0;
        const errRes = await execFileAsync(
          process.execPath,
          [HARNESS, '--profile', 'hyb-err', 'route-skills', 'Analyze server error logs and stack traces', '--top-k', '3', '--prefilter', 'hybrid'],
          {
            env: {
              ...process.env,
              HOME: home,
              JEV_CATALOG_PATH: catalogPath,
              JEV_DISABLE_RERANKER: '1',
              JEV_NO_CACHE: '1',
              JEV_RERANK_ENDPOINT: 'http://127.0.0.1:1/v1/rerank',
            },
            encoding: 'utf8',
          },
        );
        const errOut = JSON.parse(errRes.stdout);
        assert.equal(errOut.selection.strategy, 'hybrid-v2');
        assert.equal(errOut.backend.kind, 'systemone');
        assert.equal(errOut.backend.driver, 'gemini-decision');
        assert.deepEqual(errOut.attempted, ['local', 'systemone']);
        assert.equal(requests.some(r => r.url === '/v1/systemone'), true);
        assert.equal(requests.some(r => r.url === '/v1beta/decisions'), true);
      } finally {
        rmSync(home, { recursive: true, force: true });
      }
    },
  );
});
