#!/usr/bin/env node
/**
 * Disposable graph projection of essay cross-links under content/posts/.
 *
 * Source of truth for relations: relative markdown links in essay prose
 *   [text](../other-slug/)
 * Graph is disposable — never hand-edit. Regenerate after link edits.
 *
 * Usage:
 *   node scripts/project-posts-graph.mjs
 *   node scripts/project-posts-graph.mjs --stdout
 *   node scripts/project-posts-graph.mjs --mermaid
 *   node scripts/project-posts-graph.mjs --neighbors <slug>
 *   node scripts/project-posts-graph.mjs --catalog [--exclude <slug> [<slug> ...]]
 *   node scripts/project-posts-graph.mjs --interfaces <slug> [<slug> ...] [--exclude <slug> [<slug> ...]]
 *   node scripts/project-posts-graph.mjs --next-batch [B] [--part <part>] [--dry-run]
 *   node scripts/project-posts-graph.mjs --diff   # compare hashes to existing docs/posts.graph.json
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const rootIdx = args.indexOf('--root');
const root = rootIdx >= 0 && args[rootIdx + 1] ? path.resolve(args[rootIdx + 1]) : path.join(scriptDir, '..');
const postsDir = path.join(root, 'content', 'posts');
const stdout = args.includes('--stdout');
const wantMermaid = args.includes('--mermaid');
const wantDiff = args.includes('--diff');
const wantCatalog = args.includes('--catalog');
const wantInterfaces = args.includes('--interfaces');
const nextBatchIdx = args.indexOf('--next-batch');
const wantNextBatch = nextBatchIdx >= 0;
const rawNextBatchArg = wantNextBatch && args[nextBatchIdx + 1] && !args[nextBatchIdx + 1].startsWith('--')
  ? args[nextBatchIdx + 1]
  : null;
const nextBatchSizeArg = rawNextBatchArg !== null
  ? (/^\d+$/.test(rawNextBatchArg) ? Number.parseInt(rawNextBatchArg, 10) : Number.NaN)
  : 12;
const partIdx = args.indexOf('--part');
const filterPart = partIdx >= 0 && args[partIdx + 1] ? args[partIdx + 1].replace(/\.md$/, '') : null;
const dryRun = args.includes('--dry-run');
const neighborsIdx = args.indexOf('--neighbors');
const neighborsSlug = neighborsIdx >= 0 ? args[neighborsIdx + 1] : null;

function normalizeSlugArg(raw) {
  return raw
    .trim()
    .replace(/^content\/posts\//, '')
    .replace(/\.md$/, '');
}

const excludeSet = new Set();
let sawExcludeFlag = false;
const interfaceSlugs = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--exclude') {
    sawExcludeFlag = true;
    for (let j = i + 1; j < args.length && !args[j].startsWith('--'); j++) {
      for (const s of args[j].split(/[\s,]+/)) {
        const trimmed = normalizeSlugArg(s);
        if (trimmed) excludeSet.add(trimmed);
      }
      i = j;
    }
  } else if (args[i] === '--interfaces') {
    for (let j = i + 1; j < args.length && !args[j].startsWith('--'); j++) {
      for (const s of args[j].split(/[\s,]+/)) {
        const trimmed = normalizeSlugArg(s);
        if (trimmed && !interfaceSlugs.includes(trimmed)) interfaceSlugs.push(trimmed);
      }
      i = j;
    }
  }
}

const outJson = path.join(root, 'docs', 'posts.graph.json');
const outMmd = path.join(root, 'docs', 'posts.graph.mmd');

function fileHash(p) {
  if (!fs.existsSync(p)) return null;
  return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex').slice(0, 12);
}

function extractTitle(md) {
  const m = md.match(/^#\s+(.+)$/m);
  return m ? m[1].trim() : null;
}

function extractSubtitle(md) {
  const lines = md.split(/\r?\n/);
  for (let i = 1; i < Math.min(lines.length, 10); i++) {
    const line = lines[i].trim();
    if (!line) continue;
    if (line.startsWith('*') && line.endsWith('*') && line.length > 2) {
      return line;
    }
    break;
  }
  return '';
}

function extractMdLinks(md) {
  const links = [];
  const re = /\[([^\]]+)\]\(([^)]+)\)/g;
  let m;
  while ((m = re.exec(md))) {
    links.push({ text: m[1], href: m[2].trim() });
  }
  return links;
}

/** Normalize internal post href to slug, or null if not a post-relative link. */
function hrefToSlug(href) {
  if (!href || /^https?:\/\//i.test(href) || href.startsWith('mailto:') || href.startsWith('#')) {
    return null;
  }
  const cleaned = href.split('#')[0].trim();
  // Standard form: ../slug/ or ../slug
  let m = cleaned.match(/^\.\.\/([A-Za-z0-9][A-Za-z0-9_-]*)\/?$/);
  if (m) return m[1];
  // Alternate: ../slug.md
  m = cleaned.match(/^\.\.\/([A-Za-z0-9][A-Za-z0-9_-]*)\.md$/);
  if (m) return m[1];
  return null;
}

function listPostFiles() {
  if (!fs.existsSync(postsDir)) return [];
  return fs
    .readdirSync(postsDir)
    .filter((f) => f.endsWith('.md') && f !== 'README.md')
    .map((f) => path.join(postsDir, f))
    .sort();
}

function build() {
  const files = listPostFiles();
  const slugSet = new Set(files.map((f) => path.basename(f, '.md')));
  const nodesBySlug = new Map();
  const edges = [];
  const missing = [];
  const linksOutMap = new Map(); // slug -> unique target slugs in order
  const inCount = new Map();
  const outCount = new Map();

  for (const abs of files) {
    const slug = path.basename(abs, '.md');
    const md = fs.readFileSync(abs, 'utf8');
    const title = extractTitle(md) || slug;
    const hash = fileHash(abs);
    const seen = new Set();
    const linksOut = [];

    for (const link of extractMdLinks(md)) {
      const to = hrefToSlug(link.href);
      if (!to) continue;
      if (to === slug) continue;
      if (!slugSet.has(to)) {
        missing.push({ from: slug, to, label: link.text });
        continue;
      }
      edges.push({ from: slug, to, rel: 'points_to', label: link.text });
      if (!seen.has(to)) {
        seen.add(to);
        linksOut.push(to);
      }
    }

    linksOutMap.set(slug, linksOut);
    outCount.set(slug, linksOut.length);
    if (!inCount.has(slug)) inCount.set(slug, 0);

    nodesBySlug.set(slug, {
      id: `post:${slug}`,
      kind: 'post',
      slug,
      path: path.relative(root, abs),
      title,
      hash,
      in_degree: 0,
      out_degree: linksOut.length,
      links_out: linksOut,
    });
  }

  for (const e of edges) {
    inCount.set(e.to, (inCount.get(e.to) || 0) + 1);
  }
  // in_degree should count unique inbound? Plan used degree from edges; use unique sources for cleaner hubs
  const uniqueIn = new Map();
  for (const e of edges) {
    if (!uniqueIn.has(e.to)) uniqueIn.set(e.to, new Set());
    uniqueIn.get(e.to).add(e.from);
  }

  for (const [slug, node] of nodesBySlug) {
    const inDeg = uniqueIn.get(slug)?.size || 0;
    node.in_degree = inDeg;
    node.out_degree = linksOutMap.get(slug)?.length || 0;
  }

  const edgeKey = (e) => `${e.from}->${e.to}`;
  const uniqueDirected = new Set(edges.map(edgeKey));
  let oneWay = 0;
  for (const key of uniqueDirected) {
    const [from, to] = key.split('->');
    if (!uniqueDirected.has(`${to}->${from}`)) oneWay += 1;
  }

  const orphans = [...nodesBySlug.values()]
    .filter((n) => n.in_degree === 0 && n.out_degree === 0)
    .map((n) => n.slug)
    .sort();

  const hubsIn = [...nodesBySlug.values()]
    .filter((n) => n.in_degree > 0)
    .sort((a, b) => b.in_degree - a.in_degree || a.slug.localeCompare(b.slug))
    .slice(0, 20)
    .map((n) => ({ slug: n.slug, in_degree: n.in_degree }));

  const hubsOut = [...nodesBySlug.values()]
    .filter((n) => n.out_degree > 0)
    .sort((a, b) => b.out_degree - a.out_degree || a.slug.localeCompare(b.slug))
    .slice(0, 20)
    .map((n) => ({ slug: n.slug, out_degree: n.out_degree }));

  const sources = {};
  for (const [slug, node] of nodesBySlug) {
    sources[node.path] = node.hash;
  }

  // Live book (content/book/*.md): projected as its own node kind so essay-to-essay
  // hub statistics stay unchanged, while broken book links still surface as missing.
  const bookDir = path.join(root, 'content', 'book');
  const bookNodes = [];
  const bookEdges = [];
  const bookMissing = [];
  if (fs.existsSync(bookDir)) {
    const bookFiles = fs.readdirSync(bookDir).filter((f) => f.endsWith('.md')).sort();
    const bookSlugs = new Set(bookFiles.map((f) => path.basename(f, '.md')));
    for (const f of bookFiles) {
      const abs = path.join(bookDir, f);
      const bslug = path.basename(f, '.md');
      const md = fs.readFileSync(abs, 'utf8');
      const targets = new Set();
      for (const link of extractMdLinks(md)) {
        const href = link.href.split('#')[0].trim();
        let m = href.match(/^\.\.\/\.\.\/posts\/([A-Za-z0-9][A-Za-z0-9_-]*)\/?$/);
        if (m) {
          if (!slugSet.has(m[1])) {
            bookMissing.push({ from: `book:${bslug}`, to: m[1], label: link.text });
            continue;
          }
          bookEdges.push({ from: `book:${bslug}`, to: m[1], rel: 'collects', label: link.text });
          targets.add(m[1]);
          continue;
        }
        m = href.match(/^\.\.\/([a-z0-9-]+)\/?$/);
        if (m && !bookSlugs.has(m[1])) {
          bookMissing.push({ from: `book:${bslug}`, to: `book:${m[1]}`, label: link.text });
        }
      }
      sources[path.relative(root, abs)] = fileHash(abs);
      bookNodes.push({
        id: `book:${bslug}`,
        kind: 'book',
        slug: bslug,
        path: path.relative(root, abs),
        title: extractTitle(md) || bslug,
        hash: fileHash(abs),
        out_degree: targets.size,
      });
    }
  }
  missing.push(...bookMissing);

  return {
    meta: {
      projection: 'disposable',
      not_source_of_truth: true,
      regenerate: 'node scripts/project-posts-graph.mjs',
      generated_at: new Date().toISOString(),
      project: 'not-a-toe',
      source_glob: 'content/posts/*.md + content/book/*.md',
      link_pattern: '](../slug/) in posts · ](../../posts/slug/) in book',
      sources,
      stats: {
        posts: nodesBySlug.size,
        edges: edges.length,
        unique_directed: uniqueDirected.size,
        missing_targets: missing.length,
        one_way: oneWay,
        isolated: orphans.length,
        posts_with_outbound: [...nodesBySlug.values()].filter((n) => n.out_degree > 0).length,
        book_pages: bookNodes.length,
        book_edges: bookEdges.length,
        posts_reached_by_book: new Set(bookEdges.map((e) => e.to)).size,
      },
    },
    hubs_in: hubsIn,
    hubs_out: hubsOut,
    missing,
    orphans,
    nodes: [...nodesBySlug.values()].sort((a, b) => a.slug.localeCompare(b.slug)),
    edges,
    book: { nodes: bookNodes, edges: bookEdges },
  };
}

function neighborsOf(graph, slug) {
  const node = graph.nodes.find((n) => n.slug === slug);
  if (!node) return null;
  const out = node.links_out.slice();
  const inbound = graph.edges
    .filter((e) => e.to === slug)
    .map((e) => e.from);
  const inUnique = [...new Set(inbound)].sort();
  return {
    slug,
    title: node.title,
    out,
    in: inUnique,
    // 1-hop set for sleep review (neighbors only, not the seed)
    review: [...new Set([...out, ...inUnique])].sort(),
  };
}

function loadPrevious() {
  if (!fs.existsSync(outJson)) return null;
  try {
    return JSON.parse(fs.readFileSync(outJson, 'utf8'));
  } catch {
    return null;
  }
}

function diffHashes(prev, next) {
  if (!prev?.nodes) {
    return {
      seeds: next.nodes.map((n) => n.slug),
      note: 'no previous graph; all posts treated as seeds',
    };
  }
  const prevHash = new Map(prev.nodes.map((n) => [n.slug, n.hash]));
  const prevSlugs = new Set(prev.nodes.map((n) => n.slug));
  const nextSlugs = new Set(next.nodes.map((n) => n.slug));
  const added = [];
  const changed = [];
  const removed = [];
  for (const n of next.nodes) {
    if (!prevSlugs.has(n.slug)) added.push(n.slug);
    else if (prevHash.get(n.slug) !== n.hash) changed.push(n.slug);
  }
  for (const s of prevSlugs) {
    if (!nextSlugs.has(s)) removed.push(s);
  }
  return { added, changed, removed, seeds: [...added, ...changed].sort() };
}

function toMermaid(graph, maxNodes = 40) {
  // Live view: top in-degree hubs plus any of their mutual edges
  const hubSlugs = new Set(graph.hubs_in.slice(0, 18).map((h) => h.slug));
  // Include high out-degree that aren't hubs yet
  for (const h of graph.hubs_out.slice(0, 10)) hubSlugs.add(h.slug);
  const nodes = graph.nodes.filter((n) => hubSlugs.has(n.slug)).slice(0, maxNodes);
  const ids = new Set(nodes.map((n) => n.slug));
  const liveEdges = [];
  const seen = new Set();
  for (const e of graph.edges) {
    if (!ids.has(e.from) || !ids.has(e.to)) continue;
    const k = `${e.from}->${e.to}`;
    if (seen.has(k)) continue;
    seen.add(k);
    liveEdges.push(e);
  }
  const lines = [
    '%% Disposable posts lattice — regenerate; do not edit',
    '%% Source of truth: relative cross-links in content/posts/*.md',
    'flowchart LR',
    '  classDef post fill:#1a1a2e,color:#eee,stroke:#e94560',
  ];
  for (const n of nodes) {
    const safe = n.slug.replace(/[^a-zA-Z0-9_]/g, '_');
    const label = (n.title || n.slug).replace(/"/g, "'").slice(0, 32);
    lines.push(`  ${safe}["${label}"]`);
    lines.push(`  class ${safe} post`);
  }
  for (const e of liveEdges) {
    const a = e.from.replace(/[^a-zA-Z0-9_]/g, '_');
    const b = e.to.replace(/[^a-zA-Z0-9_]/g, '_');
    lines.push(`  ${a} --> ${b}`);
  }
  return `${lines.join('\n')}\n`;
}

function printNeighbors(graph, slug) {
  const n = neighborsOf(graph, slug);
  if (!n) {
    console.error(`Unknown slug: ${slug}`);
    process.exitCode = 1;
    return;
  }
  console.log(`# neighbors of ${n.slug}`);
  console.log(`title: ${n.title}`);
  console.log(`out (${n.out.length}):`);
  for (const s of n.out) console.log(`  → ${s}`);
  console.log(`in (${n.in.length}):`);
  for (const s of n.in) console.log(`  ← ${s}`);
  console.log(`review_set (${n.review.length}):`);
  for (const s of n.review) console.log(`  ${s}`);
}

function mapBookParts() {
  const partBySlug = new Map();
  const bookDir = path.join(root, 'content', 'book');
  if (!fs.existsSync(bookDir)) return partBySlug;
  const essaysHeadingRe = /^##\s+篇目\s*\/\s*Essays\s*$/;
  for (const f of fs.readdirSync(bookDir).filter((x) => x.endsWith('.md')).sort()) {
    if (f === 'preface.md' || f === 'index-of-premises.md') continue;
    const lines = fs.readFileSync(path.join(bookDir, f), 'utf8').split(/\r?\n/);
    const essaysIdx = lines.findIndex((l) => essaysHeadingRe.test(l.trim()));
    if (essaysIdx === -1) continue;
    for (const link of extractMdLinks(lines.slice(essaysIdx + 1).join('\n'))) {
      const href = link.href.split('#')[0].trim();
      const m = href.match(/^\.\.\/\.\.\/posts\/([A-Za-z0-9][A-Za-z0-9_-]*)\/?$/);
      if (m) partBySlug.set(m[1], f);
    }
  }
  return partBySlug;
}

function printCatalog(excluded) {
  const files = listPostFiles();
  const slugSet = new Set(files.map((f) => path.basename(f, '.md')));
  if (sawExcludeFlag && excluded.size === 0) {
    console.error('Error: --exclude requires at least one post slug.');
    process.exitCode = 1;
    return;
  }
  const unknown = [...excluded].filter((s) => !slugSet.has(s));
  if (unknown.length > 0) {
    console.error(`Error: --exclude unknown post slug(s): ${unknown.join(', ')}`);
    process.exitCode = 1;
    return;
  }
  const partBySlug = mapBookParts();
  const entries = [];
  let excludedCount = 0;
  for (const abs of files) {
    const slug = path.basename(abs, '.md');
    if (excluded.has(slug)) {
      excludedCount += 1;
      continue;
    }
    const md = fs.readFileSync(abs, 'utf8');
    const title = extractTitle(md) || slug;
    const subtitle = extractSubtitle(md);
    const part = partBySlug.get(slug);
    entries.push(`\`${slug}\`${part ? ` (${part})` : ''}: # ${title}${subtitle ? ` | ${subtitle}` : ''}`);
  }
  console.log(
    `# Corpus Catalog (${entries.length} posts included; ${excludedCount} excluded of ${files.length} total)\n`,
  );
  for (const line of entries) {
    console.log(line);
  }
}

function printInterfaces(targets, excluded) {
  const files = listPostFiles();
  const slugSet = new Set(files.map((f) => path.basename(f, '.md')));
  if (targets.length === 0) {
    console.error('Error: --interfaces requires at least one post slug.');
    process.exitCode = 1;
    return;
  }
  if (sawExcludeFlag && excluded.size === 0) {
    console.error('Error: --exclude requires at least one post slug.');
    process.exitCode = 1;
    return;
  }
  const unknownTargets = targets.filter((s) => !slugSet.has(s));
  if (unknownTargets.length > 0) {
    console.error(`Error: --interfaces unknown post slug(s): ${unknownTargets.join(', ')}`);
    process.exitCode = 1;
    return;
  }
  const unknownExcluded = [...excluded].filter((s) => !slugSet.has(s));
  if (unknownExcluded.length > 0) {
    console.error(`Error: --exclude unknown post slug(s): ${unknownExcluded.join(', ')}`);
    process.exitCode = 1;
    return;
  }

  const linesBySlug = new Map();
  for (const abs of files) {
    const slug = path.basename(abs, '.md');
    linesBySlug.set(slug, fs.readFileSync(abs, 'utf8').split(/\r?\n/));
  }

  for (let tIdx = 0; tIdx < targets.length; tIdx++) {
    const target = targets[tIdx];
    const included = [];
    let totalIn = 0;
    let excludedIn = 0;

    for (const [slug, lines] of linesBySlug) {
      if (slug === target) continue;
      const lineNums = [];
      for (let i = 0; i < lines.length; i++) {
        for (const link of extractMdLinks(lines[i])) {
          if (hrefToSlug(link.href) === target) {
            lineNums.push(i + 1);
            break;
          }
        }
      }
      if (lineNums.length === 0) continue;
      totalIn += 1;
      if (excluded.has(slug)) {
        excludedIn += 1;
        continue;
      }
      included.push({ slug, lineNums });
    }

    if (tIdx > 0) console.log('');
    console.log(
      `## \`${target}\` (${included.length} inbound posts; in_degree=${totalIn}; excluded=${excludedIn})`,
    );
    if (included.length === 0) {
      console.log('- (none)');
    } else {
      for (const item of included) {
        console.log(`- \`${item.slug}:${item.lineNums.join(',')}\``);
      }
    }
  }
}

function readPartOrder() {
  const buildMjs = path.join(root, 'build.mjs');
  if (!fs.existsSync(buildMjs)) {
    console.error('Error: Could not find build.mjs to read PART_ORDER');
    process.exitCode = 1;
    return null;
  }
  const src = fs.readFileSync(buildMjs, 'utf8');
  const m = src.match(/const\s+PART_ORDER\s*=\s*\[([\s\S]*?)\];/);
  if (!m) {
    console.error('Error: Could not parse PART_ORDER from build.mjs');
    process.exitCode = 1;
    return null;
  }
  const parts = [...m[1].matchAll(/'([^']+)'|"([^"]+)"/g)].map((x) => x[1] || x[2]);
  if (parts.length === 0) {
    console.error('Error: Parsed PART_ORDER in build.mjs is empty');
    process.exitCode = 1;
    return null;
  }
  return parts;
}

function deriveConcurrency(r) {
  if (r <= 4) return r;
  if (r <= 20) return 6;
  if (r <= 60) return 8;
  return 12;
}

/**
 * Compute the union of post slugs present in `content/posts/` across all resolvable
 * `@<sha>` tokens in `- N:` lines of `work/wave.md` via O(1) `git ls-tree`.
 * Returns null when no `- N:` SHA exists or none resolve in git (all live posts eligible).
 */
function computeOriginFrontierPosts(waveText) {
  if (!waveText) return null;
  const shas = [];
  const seenShas = new Set();
  const originLineRe = /^-\s+N:\s*(.+)$/gm;
  const originTokenRe = /([A-Za-z0-9][A-Za-z0-9_-]*)@([0-9a-fA-F]{7,40})\b/g;
  let lineMatch;
  while ((lineMatch = originLineRe.exec(waveText)) !== null) {
    let tokMatch;
    while ((tokMatch = originTokenRe.exec(lineMatch[1])) !== null) {
      const sha = tokMatch[2].toLowerCase();
      if (!seenShas.has(sha)) {
        seenShas.add(sha);
        shas.push(sha);
      }
    }
  }
  if (shas.length === 0) return null;

  const frontier = new Set();
  let resolvedAny = false;
  for (const sha of shas) {
    let stdout;
    try {
      stdout = execFileSync(
        'git',
        ['-C', root, 'ls-tree', '--name-only', '-z', sha, '--', 'content/posts/'],
        { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] },
      );
    } catch {
      continue;
    }
    const shaPosts = [];
    for (const rawEntry of stdout.split('\0')) {
      if (!rawEntry || !rawEntry.startsWith('content/posts/')) continue;
      const name = rawEntry.slice('content/posts/'.length);
      if (name.includes('/') || !name.endsWith('.md') || name === 'README.md') continue;
      shaPosts.push(name.slice(0, -3));
    }
    if (shaPosts.length > 0) {
      resolvedAny = true;
      for (const s of shaPosts) frontier.add(s);
    }
  }
  return resolvedAny ? frontier : null;
}

/** Write docs/posts.graph.json only when content beyond meta.generated_at changed. */
function writeGraphIfChanged(builtGraph) {
  if (fs.existsSync(outJson)) {
    const existing = fs.readFileSync(outJson, 'utf8');
    try {
      const prev = JSON.parse(existing);
      if (typeof prev?.meta?.generated_at === 'string') {
        const candidate = {
          ...builtGraph,
          meta: { ...builtGraph.meta, generated_at: prev.meta.generated_at },
        };
        if (`${JSON.stringify(candidate, null, 2)}\n` === existing) {
          return false;
        }
      }
    } catch {
      // Rewrite if existing projection is not valid JSON.
    }
  }
  fs.mkdirSync(path.dirname(outJson), { recursive: true });
  fs.writeFileSync(outJson, `${JSON.stringify(builtGraph, null, 2)}\n`);
  return true;
}

function runNextBatch(builtGraph, batchSize, partFilter, isDryRun) {
  if (!(Number.isInteger(batchSize) && batchSize > 0)) {
    console.error('Error: --next-batch requires a positive integer (use --dry-run for read-only probes)');
    process.exitCode = 2;
    return;
  }
  const bSize = batchSize;
  if (!isDryRun) {
    writeGraphIfChanged(builtGraph);
  }

  const partOrder = readPartOrder();
  if (!partOrder) return;
  const partBySlug = mapBookParts();
  const bookDir = path.join(root, 'content', 'book');
  const essaysHeadingRe = /^##\s+篇目\s*\/\s*Essays\s*$/;
  const orderedEssays = [];
  for (const part of partOrder) {
    if (partFilter && part !== partFilter) continue;
    const partFile = path.join(bookDir, `${part}.md`);
    if (!fs.existsSync(partFile)) continue;
    const lines = fs.readFileSync(partFile, 'utf8').split(/\r?\n/);
    const essaysIdx = lines.findIndex((l) => essaysHeadingRe.test(l.trim()));
    if (essaysIdx === -1) continue;
    for (const link of extractMdLinks(lines.slice(essaysIdx + 1).join('\n'))) {
      const href = link.href.split('#')[0].trim();
      const m = href.match(/^\.\.\/\.\.\/posts\/([A-Za-z0-9][A-Za-z0-9_-]*)\/?$/);
      if (m) orderedEssays.push({ slug: m[1], part: `content/book/${part}.md` });
    }
  }

  const wavePath = path.join(root, 'work', 'wave.md');
  const waveText = fs.existsSync(wavePath) ? fs.readFileSync(wavePath, 'utf8') : '';
  const waveLines = waveText.split(/\r?\n/);

  const visited = new Set();
  const visitedSectionSlugs = new Set();
  const settledVisited = new Set();
  const checkedBatchSlugs = [];
  const checkedBatchSeen = new Set();
  const batched = new Set();
  let lastBatchNum = 0;
  let currentBatchSection = null;
  let inVisitedSection = false;
  const batches = new Map();

  for (const line of waveLines) {
    const bm = line.match(/^##\s+Deep Sleep Batch\s+(\d+)\b/);
    if (bm) {
      lastBatchNum = Math.max(lastBatchNum, Number.parseInt(bm[1], 10));
      currentBatchSection = Number.parseInt(bm[1], 10);
      inVisitedSection = false;
      batches.set(currentBatchSection, []);
      continue;
    }
    if (/^##\s+/.test(line)) {
      currentBatchSection = null;
      inVisitedSection = /^##\s+Visited\b/.test(line);
      continue;
    }
    const itemMatch = line.match(/^-\s+(?:\[([ xX]|HOLD[^\]]*)\]\s+)?`([^`]+)`/);
    if (itemMatch) {
      const status = itemMatch[1] ?? null;
      const slug = itemMatch[2].trim();
      const isChecked = status === 'x' || status === 'X';
      const isSleepScopedBookSync =
        slug.startsWith('_book:') && currentBatchSection === null && !inVisitedSection;
      if (!isSleepScopedBookSync) {
        visited.add(slug);
      }
      if (currentBatchSection === null) {
        if (inVisitedSection && status === null) visitedSectionSlugs.add(slug);
        if (!isSleepScopedBookSync && (status === null || isChecked)) settledVisited.add(slug);
      } else {
        if (isChecked) {
          settledVisited.add(slug);
          if (!checkedBatchSeen.has(slug)) {
            checkedBatchSeen.add(slug);
            checkedBatchSlugs.push(slug);
          }
        }
        batched.add(slug);
        batches.get(currentBatchSection).push({ slug, checked: isChecked, rawStatus: status });
      }
    }
  }

  const todoPath = path.join(root, 'work', 'todo.md');
  const todoLines = fs.existsSync(todoPath) ? fs.readFileSync(todoPath, 'utf8').split(/\r?\n/) : [];
  const todoPostMeta = new Map();
  const todoPostOrder = [];
  const todoBookSurfaceSet = new Set();
  const validBookSurfaces = new Set(['_book:preface', ...partOrder.map((p) => `_book:${p}`), '_book:index-of-premises']);

  for (let idx = 0; idx < todoLines.length; idx++) {
    const line = todoLines[idx];
    if (!/^-\s+\[\s\]\s+/.test(line)) continue;
    const bookSurfMatches = [...line.matchAll(/(?<![A-Za-z0-9_/-])`?(_book:[a-z0-9-]+)`?(?![A-Za-z0-9_/@-])/g)]
      .map((m) => m[1])
      .filter((b) => validBookSurfaces.has(b));
    if (bookSurfMatches.length > 0) {
      for (const bNode of bookSurfMatches) {
        todoBookSurfaceSet.add(bNode);
      }
      continue;
    }
    const evalMatch = line.match(/Evaluate\s+fresh\s+in\s+`?\/deep-sleep`?[^:\n]*:/i);
    if (!evalMatch || evalMatch.index === undefined) continue;
    const priorMatch = line.match(/with\s+`([^`]+@[0-9a-f]+)`\s+as related material/);
    const prior = priorMatch ? priorMatch[1] : null;
    const tail = line.slice(evalMatch.index + evalMatch[0].length);
    for (const m of tail.matchAll(/`([A-Za-z0-9][A-Za-z0-9_-]*)`(?:\s*\(`([^`]+)`[^)]*\))?/g)) {
      const candSlug = m[1];
      const locator = m[2] || null;
      if (!partBySlug.has(candSlug)) continue;
      if (partFilter && partBySlug.get(candSlug) !== `${partFilter}.md`) continue;
      if (!todoPostMeta.has(candSlug)) {
        todoPostMeta.set(candSlug, {
          source: `work/todo.md:${idx + 1}`,
          related: prior ? `${prior}${locator ? ` (${locator})` : ''}` : (locator || 'none'),
        });
        todoPostOrder.push(candSlug);
      }
    }
  }

  const frontierPosts = computeOriginFrontierPosts(waveText);
  const deferredSet = new Set();
  const deferredPostFrontier = [];
  if (frontierPosts !== null) {
    for (const item of orderedEssays) {
      if (!frontierPosts.has(item.slug) && !todoPostMeta.has(item.slug)) {
        deferredSet.add(item.slug);
        if (!settledVisited.has(item.slug) && !deferredPostFrontier.includes(item.slug)) {
          deferredPostFrontier.push(item.slug);
        }
      }
    }
  }
  const eligibleEssays = deferredSet.size > 0
    ? orderedEssays.filter((e) => !deferredSet.has(e.slug))
    : orderedEssays;

  // Case A: resume unchecked nodes in the latest batch if any remain
  // (skipping slugs already settled unless an open work/todo.md item explicitly requests re-evaluation)
  const latestItems = batches.get(lastBatchNum) || [];
  const uncheckedInLatest = latestItems.filter(
    (it) =>
      !it.checked &&
      !(it.rawStatus || '').startsWith('HOLD') &&
      !deferredSet.has(it.slug) &&
      (todoPostMeta.has(it.slug) || todoBookSurfaceSet.has(it.slug) || !settledVisited.has(it.slug)),
  );
  if (uncheckedInLatest.length > 0) {
    const selected = uncheckedInLatest.map((it) => {
      const pFile = partBySlug.get(it.slug);
      const meta = todoPostMeta.get(it.slug);
      return {
        slug: it.slug,
        part: it.slug.startsWith('_book:')
          ? `content/book/${it.slug.slice(6)}.md`
          : pFile
            ? `content/book/${pFile}`
            : 'unknown',
        source: meta
          ? meta.source
          : todoBookSurfaceSet.has(it.slug)
            ? 'work/todo.md'
            : it.slug.startsWith('_book:')
              ? 'book_surface'
              : 'book_order',
        related: meta ? meta.related : 'none',
      };
    });
    const unvisitedPosts = eligibleEssays.filter((e) => !visited.has(e.slug)).length;
    const bookAll = ['_book:preface', ...partOrder.map((p) => `_book:${p}`), '_book:index-of-premises'];
    const unvisitedBook = partFilter ? 0 : bookAll.filter((b) => !visited.has(b)).length;
    const w = deriveConcurrency(selected.length);
    console.log(
      `BATCH: ${lastBatchNum} (mode=resume, count=${selected.length}, concurrency=${w}, remaining_after=${unvisitedPosts + unvisitedBook})`,
    );
    selected.forEach((item, i) => {
      console.log(`${i + 1}. ${item.slug} | part=${item.part} | source=${item.source} | related=${item.related}`);
    });
    if (deferredPostFrontier.length > 0) {
      console.log(`DEFERRED_POST_FRONTIER: ${deferredPostFrontier.join(', ')}`);
    }
    return;
  }

  // Case B: build Queue 1 (leading todo post items + unvisited essays in book order) + Queue 2 (book surfaces)
  const queue = [];
  const queuedSet = new Set();

  for (const slug of todoPostOrder) {
    if (queuedSet.has(slug)) continue;
    const pFile = partBySlug.get(slug);
    const meta = todoPostMeta.get(slug);
    queue.push({
      slug,
      part: pFile ? `content/book/${pFile}` : 'unknown',
      source: meta.source,
      related: meta.related,
    });
    queuedSet.add(slug);
  }

  for (const item of eligibleEssays) {
    if (visited.has(item.slug) || queuedSet.has(item.slug)) continue;
    queue.push({
      slug: item.slug,
      part: item.part,
      source: 'book_order',
      related: 'none',
    });
    queuedSet.add(item.slug);
  }

  const bookSurfaces = ['_book:preface', ...partOrder.map((p) => `_book:${p}`), '_book:index-of-premises'];
  if (!partFilter) {
    for (const bNode of bookSurfaces) {
      if ((visited.has(bNode) && !todoBookSurfaceSet.has(bNode)) || queuedSet.has(bNode)) {
        continue;
      }
      queue.push({
        slug: bNode,
        part: `content/book/${bNode.slice(6)}.md`,
        source: todoBookSurfaceSet.has(bNode) ? 'work/todo.md' : 'book_surface',
        related: 'none',
      });
      queuedSet.add(bNode);
    }
  }

  const nextNum = lastBatchNum + 1;
  const selected = queue.slice(0, bSize);
  const visitedAfter = new Set([...visited, ...selected.map((x) => x.slug)]);
  const remPosts = eligibleEssays.filter((e) => !visitedAfter.has(e.slug)).length;
  const remBook = partFilter ? 0 : bookSurfaces.filter((b) => !visitedAfter.has(b)).length;
  const remainingAfter = remPosts + remBook;
  const w = deriveConcurrency(selected.length);

  if (!isDryRun && fs.existsSync(wavePath)) {
    const newlySettledSlugs = checkedBatchSlugs.filter((s) => !visitedSectionSlugs.has(s));
    let updatedWave = waveText.trimEnd();
    let changed = false;

    if (newlySettledSlugs.length > 0) {
      const lines = updatedWave.split(/\r?\n/);
      const visHeaderIdx = lines.findIndex((l) => /^##\s+Visited\b/.test(l));
      if (visHeaderIdx !== -1) {
        let insertAt = visHeaderIdx + 1;
        while (insertAt < lines.length && lines[insertAt].startsWith('- ')) {
          insertAt += 1;
        }
        const totalVis = (insertAt - (visHeaderIdx + 1)) + newlySettledSlugs.length;
        lines[visHeaderIdx] = `## Visited (${totalVis})`;
        lines.splice(insertAt, 0, ...newlySettledSlugs.map((s) => `- \`${s}\``));
        updatedWave = lines.join('\n');
        changed = true;
      }
    }

    if (selected.length > 0) {
      const batchLines = [
        '',
        `## Deep Sleep Batch ${nextNum} (${selected.length})`,
        ...selected.map((x) => `- [ ] \`${x.slug}\``),
        '',
      ];
      updatedWave = updatedWave + '\n' + batchLines.join('\n');
      changed = true;
    } else if (changed) {
      updatedWave = updatedWave + '\n';
    }

    if (changed) {
      fs.writeFileSync(wavePath, updatedWave);
    }
  }

  console.log(
    `BATCH: ${nextNum} (mode=${isDryRun ? 'dry_run' : 'new'}, count=${selected.length}, concurrency=${w}, remaining_after=${remainingAfter})`,
  );
  selected.forEach((item, i) => {
    console.log(`${i + 1}. ${item.slug} | part=${item.part} | source=${item.source} | related=${item.related}`);
  });
  if (deferredPostFrontier.length > 0) {
    console.log(`DEFERRED_POST_FRONTIER: ${deferredPostFrontier.join(', ')}`);
  }
}

function main() {
  if (wantCatalog) {
    printCatalog(excludeSet);
    return;
  }

  if (wantInterfaces) {
    printInterfaces(interfaceSlugs, excludeSet);
    return;
  }

  const graph = build();

  if (wantNextBatch) {
    runNextBatch(graph, nextBatchSizeArg, filterPart, dryRun);
    return;
  }

  if (neighborsSlug) {
    printNeighbors(graph, neighborsSlug);
    return;
  }

  if (wantDiff) {
    const prev = loadPrevious();
    const d = diffHashes(prev, graph);
    console.log(JSON.stringify(d, null, 2));
    if (d.seeds?.length) {
      console.log('\n# review sets for seeds');
      for (const seed of d.seeds) {
        const n = neighborsOf(graph, seed);
        if (!n) continue;
        console.log(`\nseed: ${seed}`);
        console.log(`  review (${n.review.length}): ${n.review.join(', ') || '(none)'}`);
      }
    }
    return;
  }

  if (stdout) {
    process.stdout.write(`${JSON.stringify(graph, null, 2)}\n`);
    return;
  }

  const wrote = writeGraphIfChanged(graph);
  console.log(
    wrote
      ? `Wrote ${path.relative(root, outJson)}`
      : `Unchanged ${path.relative(root, outJson)} (already current)`,
  );
  const s = graph.meta.stats;
  console.log(
    `  posts=${s.posts} edges=${s.edges} unique=${s.unique_directed} missing=${s.missing_targets} one_way=${s.one_way} isolated=${s.isolated} with_out=${s.posts_with_outbound}`,
  );
  console.log(`  book_pages=${s.book_pages} book_edges=${s.book_edges} posts_reached_by_book=${s.posts_reached_by_book}`);
  if (graph.missing.length) {
    console.log('  missing targets:');
    for (const m of graph.missing.slice(0, 20)) {
      console.log(`    ${m.from} → ${m.to}`);
    }
  }
  console.log('  hubs_in:');
  for (const h of graph.hubs_in.slice(0, 8)) {
    console.log(`    ${h.in_degree}\t${h.slug}`);
  }
  if (wantMermaid) {
    fs.writeFileSync(outMmd, toMermaid(graph));
    console.log(`Wrote ${path.relative(root, outMmd)}`);
  }
  console.log('Projection only — regenerate after link edits. Prose links are ground.');
}

main();
