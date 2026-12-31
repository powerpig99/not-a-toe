#!/usr/bin/env python3
"""
Audit the live book (content/book/*.md) against the essay corpus.

Structure lives only as relative links in content/book/*.md; this audit verifies
that the links form a complete, single-placement reading of the corpus and that
the authored book prose obeys the same invariants as essays.

Usage:
  python3 scripts/audit-book.py              # full audit
  python3 scripts/audit-book.py --slug <s>   # placement check for one post (ship step)

Exit code 0 = CLEAN PASS or PASSED WITH ADVISORIES, 1 = FAILED.
"""
import argparse
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / 'content' / 'posts'
BOOK_DIR = ROOT / 'content' / 'book'
BUILD = ROOT / 'build.mjs'

BANNED = ['纯粹', '绝对', '完全', '彻底', '绝不', '通常', '往往', '或许', '某种意义上',
          '降维重构', '本质', '根本', '自始至终', '缰绳', '物理现实', '平庸', '物理意志']


def has_banned(word, text):
    if word == '绝不':
        return bool(re.search(r'(?<![拒杜])绝不', text))
    return word in text
# Documented premise-naming exceptions in content/book/index-of-premises.md where a banned-list
# word directly names the target stance/claim under dissection (Logical Coherence over Rules).
DOCUMENTED_INDEX_ADVISORIES = {
    ('卡尔·波普尔 / Karl Popper', '完全'): (
        'names the target premise under dissection ("是否拥抱理性本身是一道不能完全由理性论证裁决的抉择" / '
        '"the choice to embrace reason is itself a decision not completely decidable by rational argument")'
    ),
    ('科学可被全盘公式化 / Science as Fully Formalizable', '完全'): (
        'names the target premise under dissection ("科学在其前提之内可以完全公式化" / '
        '"Science can be fully formalized within its premises")'
    ),
}
TITLE_DELIMS = ['：', ':', ' - ', ' — ', '——']
LABELS = {
    '科学 / Scientific', '数学 / Mathematical', '哲学 / Philosophical', '宗教 / Religious',
    '意识形态 / Ideological', '经济 / Economic', '技术 / Technological', '成功学 / Self-Help',
}
ESSAYS_RE = re.compile(r'^##\s+篇目\s*/\s*Essays\s*$')
LINK_RE = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
POST_HREF_RE = re.compile(r'^\.\./\.\./posts/([A-Za-z0-9][A-Za-z0-9_-]*)/?(#.*)?$')
BOOK_HREF_RE = re.compile(r'^\.\./([a-z0-9-]+)/?(#.*)?$')
CJK_RE = re.compile(r'[\u3400-\u9fff]')
LATIN_WORD_RE = re.compile(r'[A-Za-z]{2,}')


def part_order():
    src = BUILD.read_text(encoding='utf-8')
    m = re.search(r'const PART_ORDER = \[(.*?)\];', src, re.S)
    if not m:
        sys.exit('Cannot find PART_ORDER in build.mjs')
    return re.findall(r"'([^']+)'", m.group(1))


def book_volumes():
    src = BUILD.read_text(encoding='utf-8')
    m = re.search(r'const BOOK_VOLUMES = \[(.*?)\n\];', src, re.S)
    if not m:
        return None
    block = m.group(1)
    vols = []
    for vm in re.finditer(r'\{(.*?)\}', block, re.S):
        entry = vm.group(1)
        id_m = re.search(r"id:\s*'([^']+)'", entry)
        num_m = re.search(r"number:\s*(\d+)", entry)
        parts_m = re.search(r"parts:\s*\[(.*?)\]", entry, re.S)
        if not (id_m and num_m and parts_m):
            continue
        vols.append({
            'id': id_m.group(1),
            'number': int(num_m.group(1)),
            'parts': re.findall(r"'([^']+)'", parts_m.group(1)),
        })
    return vols


def audit_volumes(order, errors, passed):
    vols = book_volumes()
    if vols is None:
        errors.append('Cannot find BOOK_VOLUMES in build.mjs')
        return
    ids = [v['id'] for v in vols]
    if len(ids) != len(set(ids)):
        errors.append('BOOK_VOLUMES contains duplicate volume ids')
    nums = [v['number'] for v in vols]
    if nums != list(range(len(vols))):
        errors.append(f'BOOK_VOLUMES numbers must be sequential starting at 0 (got {nums})')
    flat = [p for v in vols for p in v['parts']]
    if flat != order:
        errors.append(f'BOOK_VOLUMES flattened parts ({len(flat)}) do not match PART_ORDER ({len(order)}) 1:1 in exact order')
    else:
        numbered = [v for v in vols if v['number'] > 0]
        passed.append(f'volumes: Preface + {len(numbered)} volumes match PART_ORDER 1:1 ({len(flat)} parts)')


def post_slugs():
    return sorted(p.stem for p in POSTS_DIR.glob('*.md') if p.name != 'README.md')


def post_titles():
    titles = {}
    for p in POSTS_DIR.glob('*.md'):
        if p.name == 'README.md':
            continue
        first = p.read_text(encoding='utf-8').splitlines()[0] if p.stat().st_size else ''
        titles[p.stem] = first[2:].strip() if first.startswith('# ') else ''
    return titles


def creation_dates():
    """slug -> first-commit date (YYYY-MM-DD), following renames (-M), single git pass."""
    out = subprocess.run(
        ['git', 'log', '--reverse', '-M', '--name-status', '--format=@%cs', '--', 'content/posts'],
        cwd=ROOT, capture_output=True, text=True, check=False,
    ).stdout
    dates, current = {}, None
    for line in out.splitlines():
        if line.startswith('@'):
            current = line[1:]
            continue
        parts = line.split('\t')
        if not parts or not parts[0]:
            continue
        status = parts[0][0]
        if status == 'A' and len(parts) >= 2 and parts[1].startswith('content/posts/') and parts[1].endswith('.md'):
            slug = Path(parts[1]).stem
            if slug not in dates:
                dates[slug] = current
        elif status == 'R' and len(parts) >= 3 and parts[2].startswith('content/posts/') and parts[2].endswith('.md'):
            old_slug = Path(parts[1]).stem
            new_slug = Path(parts[2]).stem
            dates[new_slug] = dates.get(old_slug, current)
    return dates


def strip_links(text):
    return LINK_RE.sub('', text)


def lang_of(paragraph):
    cjk = len(CJK_RE.findall(paragraph))
    latin = len(LATIN_WORD_RE.findall(paragraph))
    if cjk >= 8 and cjk >= latin:
        return 'zh'
    if latin >= 4:
        return 'en'
    return '?'


def paragraphs(lines):
    paras, buf = [], []
    for line in lines:
        if line.strip():
            buf.append(line.strip())
        elif buf:
            paras.append(' '.join(buf))
            buf = []
    if buf:
        paras.append(' '.join(buf))
    return paras


def check_prose(name, title, lines, errors, warnings):
    """Common authored-prose invariants for a book page (excluding link labels)."""
    if any(d in title for d in TITLE_DELIMS):
        errors.append(f'{name}: title contains a compound delimiter: {title}')
    body = '\n'.join(lines)
    scan = strip_links(title + '\n' + body)
    for w in BANNED:
        if has_banned(w, scan):
            warnings.append(f'{name}: banned-list word "{w}" (allowed only where it names the object)')
    if re.search(r'\$(?!\d)', scan):
        errors.append(f'{name}: raw "$" found')
    for href in (m.group(2) for m in LINK_RE.finditer(body)):
        if re.match(r'^https?://', href):
            errors.append(f'{name}: absolute URL in book prose: {href}')


def check_alternation(name, prose_lines, errors):
    paras = [p for p in paragraphs(prose_lines)
             if not p.startswith('#') and not (p.startswith('*') and p.endswith('*'))]
    langs = [lang_of(p) for p in paras]
    expected = 'zh'
    for i, lang in enumerate(langs):
        if lang == '?':
            continue
        if lang != expected:
            errors.append(f'{name}: paragraph {i + 1} is {lang}, expected {expected} (CN/EN alternation)')
            return
        expected = 'en' if expected == 'zh' else 'zh'
    if expected == 'en' and langs:
        errors.append(f'{name}: final Chinese paragraph has no English counterpart')


def read_book_file(slug):
    path = BOOK_DIR / f'{slug}.md'
    if not path.exists():
        return None, None
    lines = path.read_text(encoding='utf-8').splitlines()
    return lines[0][2:].strip() if lines and lines[0].startswith('# ') else '', lines[1:]


def audit_parts(order, slugs, errors, warnings, titles=None):
    if titles is None:
        titles = post_titles()
    placement = {}
    per_part = {}
    for slug in order:
        title, lines = read_book_file(slug)
        if lines is None:
            errors.append(f'content/book/{slug}.md missing')
            continue
        idx = next((i for i, l in enumerate(lines) if ESSAYS_RE.match(l.strip())), None)
        if idx is None:
            errors.append(f'{slug}.md: no "## 篇目 / Essays" section')
            idx = len(lines)
        prose, essays = lines[:idx], lines[idx + 1:]
        check_prose(f'{slug}.md', title, prose, errors, warnings)
        check_alternation(f'{slug}.md', prose, errors)
        if not any(l.strip().startswith('*') and l.strip().endswith('*') for l in prose[:4]):
            errors.append(f'{slug}.md: missing italic subtitle line')
        listed = []
        for line in essays:
            for m in LINK_RE.finditer(line):
                pm = POST_HREF_RE.match(m.group(2).strip())
                if not pm or pm.group(1) not in slugs:
                    errors.append(f'{slug}.md: unresolved essay link {m.group(2)}')
                    continue
                s = pm.group(1)
                if titles.get(s) and m.group(1).strip() != titles[s]:
                    errors.append(f'{slug}.md: essay link anchor "{m.group(1).strip()}" != H1 "{titles[s]}" ({s})')
                if s in placement:
                    errors.append(f'{s} placed in two parts: {placement[s]} and {slug}')
                    continue
                placement[s] = slug
                listed.append(s)
        per_part[slug] = listed
    return placement, per_part


def audit_index(slugs, errors, warnings, titles=None):
    if titles is None:
        titles = post_titles()
    title, lines = read_book_file('index-of-premises')
    if lines is None:
        errors.append('content/book/index-of-premises.md missing')
        return {}, Counter(), Counter(), set()
    intro_end = next((i for i, l in enumerate(lines) if l.startswith('## ')), len(lines))
    check_prose('index-of-premises.md (intro)', title, lines[:intro_end], errors, warnings)
    check_alternation('index-of-premises.md (intro)', lines[:intro_end], errors)

    entries, section, entry = {}, None, None
    by_label, by_section = Counter(), Counter()
    linked = set()

    def finish():
        if not entry:
            return
        key = f"{section}:{entry['title']}"
        if key in entries:
            errors.append(f'index: duplicate entry {key}')
        entries[key] = entry
        if not entry['label']:
            errors.append(f"index: {entry['title']} has no label line")
        elif entry['label'] not in LABELS:
            errors.append(f"index: {entry['title']} has unknown label `{entry['label']}`")
        langs = [lang_of(p) for p in entry['paras']]
        if langs[:2] != ['zh', 'en']:
            errors.append(f"index: {entry['title']} needs one Chinese then one English premise sentence (got {langs})")
        if not entry['links']:
            errors.append(f"index: {entry['title']} has no post link")
        by_label[entry['label']] += 1
        by_section[section] += 1

    for raw in lines[intro_end:]:
        line = raw.strip()
        if line.startswith('### '):
            finish()
            entry = {'title': line[4:].strip(), 'label': '', 'paras': [], 'links': []}
            if ' / ' not in entry['title']:
                errors.append(f"index: entry heading not bilingual: {entry['title']}")
            continue
        if line.startswith('## '):
            finish()
            entry = None
            section = line[3:].strip()
            continue
        if not line or entry is None:
            continue
        if re.fullmatch(r'`[^`]+`', line):
            entry['label'] = line[1:-1]
        elif line.startswith('→'):
            for m in LINK_RE.finditer(line):
                pm = POST_HREF_RE.match(m.group(2).strip())
                if not pm or pm.group(1) not in slugs:
                    errors.append(f"index: {entry['title']} unresolved link {m.group(2)}")
                    continue
                s = pm.group(1)
                if titles.get(s) and m.group(1).strip() != titles[s]:
                    errors.append(f"index: {entry['title']} link anchor \"{m.group(1).strip()}\" != H1 \"{titles[s]}\" ({s})")
                if s in entry['links']:
                    errors.append(f"index: {entry['title']} links {s} twice")
                entry['links'].append(s)
                linked.add(s)
        else:
            entry['paras'].append(line)
            scan = strip_links(line)
            for w in BANNED:
                if has_banned(w, scan):
                    reason = DOCUMENTED_INDEX_ADVISORIES.get((entry['title'], w))
                    if reason:
                        warnings.append(
                            f"index: {entry['title']} word \"{w}\" [DOCUMENTED EXCEPTION: {reason}]"
                        )
                    else:
                        warnings.append(
                            f"index: {entry['title']} banned-list word \"{w}\" (allowed only where it names the object)"
                        )
            if re.search(r'\$(?!\d)', scan):
                errors.append(f"index: {entry['title']} raw \"$\"")
    finish()
    return entries, by_label, by_section, linked


def audit_preface(errors, warnings):
    title, lines = read_book_file('preface')
    if lines is None:
        errors.append('content/book/preface.md missing')
        return
    check_prose('preface.md', title, lines, errors, warnings)
    check_alternation('preface.md', lines, errors)
    for m in LINK_RE.finditer('\n'.join(lines)):
        href = m.group(2).strip()
        if not (POST_HREF_RE.match(href) or BOOK_HREF_RE.match(href)):
            errors.append(f'preface.md: link must be relative (../../posts/<slug>/ or ../<part>/): {href}')


def report(errors, warnings, passed):
    print('\n[PASSED INVARIANTS]')
    for p in passed:
        print(f'  ✓ {p}')
    if warnings:
        print('\n[CONTEXTUAL WARNINGS / DRIFT ADVISORIES]')
        for w in warnings:
            print(f'  ⚠ {w}')
    if errors:
        print('\n[CRITICAL VIOLATIONS]')
        for e in errors[:200]:
            print(f'  ✗ {e}')
        if len(errors) > 200:
            print(f'  … {len(errors) - 200} more')
        print('\nResult: FAILED.')
        return 1
    print('\nResult: PASSED WITH ADVISORIES.' if warnings else '\nResult: CLEAN PASS.')
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--slug')
    args = ap.parse_args()

    order = part_order()
    slugs = set(post_slugs())
    titles = post_titles()
    errors, warnings, passed = [], [], []

    print('=' * 70)
    print('BOOK AUDIT' + (f': placement of {args.slug}' if args.slug else ''))
    print('=' * 70)

    placement, per_part = audit_parts(order, slugs, errors, warnings, titles)

    if args.slug:
        if args.slug not in slugs:
            errors.append(f'unknown post slug {args.slug}')
        elif args.slug not in placement:
            errors.append(f'{args.slug} is not placed in any part (add it to the "## 篇目 / Essays" list of one content/book/<part>.md)')
        else:
            part = placement[args.slug]
            passed.append(f'{args.slug} placed in part `{part}` (position {per_part[part].index(args.slug) + 1}/{len(per_part[part])})')
            if per_part[part][-1] != args.slug:
                warnings.append(f'{args.slug} is not last in `{part}`; parts list essays in the order written')
            _, _, _, linked = audit_index(slugs, [], [], titles)
            if args.slug in linked:
                passed.append(f'{args.slug} is linked from the Index of Premises')
            else:
                warnings.append(f'{args.slug} has no Index of Premises entry; add/extend entries for figures, theories, or concepts it substantively dissects')
        return report(errors, warnings, passed)

    audit_volumes(order, errors, passed)
    audit_preface(errors, warnings)
    entries, by_label, by_section, linked = audit_index(slugs, errors, warnings, titles)

    unplaced = sorted(slugs - set(placement))
    if unplaced:
        errors.append(f'{len(unplaced)} post(s) not placed: {", ".join(unplaced)}')
    else:
        passed.append(f'coverage {len(placement)}/{len(slugs)} posts, each in exactly one part')

    dates = creation_dates()
    for part, listed in per_part.items():
        seq = [dates.get(s, '9999') for s in listed]
        if seq != sorted(seq):
            warnings.append(f'part `{part}` is not in the order written')
    passed.append('parts: ' + ', '.join(f'{p}={len(per_part.get(p, []))}' for p in order))

    if entries:
        passed.append(f'index: {len(entries)} entries · ' + ' · '.join(f'{k} {v}' for k, v in by_section.items()))
        passed.append('index labels: ' + ' · '.join(f'{k} {v}' for k, v in sorted(by_label.items(), key=lambda kv: -kv[1])))
        passed.append(f'index reaches {len(linked)}/{len(slugs)} posts')

    return report(errors, warnings, passed)


if __name__ == '__main__':
    sys.exit(main())
