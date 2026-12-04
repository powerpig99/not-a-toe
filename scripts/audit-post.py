#!/usr/bin/env python3
"""
Diagnostic audit script for post authoring invariants and workflow drift detection.

Philosophy:
  "非必要不变更，防止无意识漂移。"
  Standard conventions should remain consistent by default across sessions.
  They are not dogmatic straightjackets: intentional, context-driven variations
  are permitted when specifically required, but accidental erosion and negligence
  are caught before release.

Checks:
  1. Title and subtitle separation (clean `# Title` without compound delimiters, single-sentence `*Subtitle*` on Line 3, narrative lead on Line 5+)
  2. Prose over lists by default (flags lists outside mermaid as an advisory, not a failure)
  3. Historical Mermaid inline dark-theme styling (#161b22, #0d1117, semantic color borders)
  4. Bilingual diagram parallelism (Chinese/English paired diagrams)
  5. Relative internal cross-links resolution (all ../slug/ exist; no absolute URLs)
  6. Banned words, essentialist cliches & English absolute linguistic decorations (advisory in context: barred where the prose describes or evaluates with them, allowed where they name an analyzed object)
  7. LaTeX syntax prohibition (0 $ or $$ math delimiters; currency $ before a digit allowed; Unicode math only)
  8. Walkthrough structure (canonical live URL header, cover embed, Mermaid inventory, cuts; no fake domains)
  9. (Retired 2026-10-12: companion prompt checks removed)
  10. Mandatory companion cover art (assets/covers/<slug>.(jpg|png|webp) present, non-empty, and registered in STYLES.md)

Usage:
  python3 scripts/audit-post.py [slug_or_path ...]
  python3 scripts/audit-post.py --allow-lists [slug_or_path ...]
  python3 scripts/audit-post.py --walkthrough <path_to_walkthrough.md> [slug_or_path]
"""

import sys
import os
import re
import struct
import argparse
from pathlib import Path

BANNED_WORDS = [
    '纯粹', '绝对', '完全', '彻底', '绝不', '通常', '往往', '或许',
    '某种意义上', '降维重构', '本质', '根本', '自始至终', '缰绳',
    '物理现实', '平庸', '物理意志'
]

EN_ABSOLUTE_DECORATIONS = [
    'sole', 'solely', 'merely', 'strictly', 'purely', 'wholly',
    'entirely', 'utterly', 'literally', 'undivided', 'precisely',
    'identically', 'exact', 'exactly', 'absolutely', 'completely',
    'totally', 'uniquely', 'outright'
]
EN_ABS_RE = re.compile(r'\b(?:' + '|'.join(EN_ABSOLUTE_DECORATIONS) + r')\b', re.IGNORECASE)

ZH_CHAR_RE = re.compile(r'[\u4e00-\u9fff]')
EN_WORD_RE = re.compile(r'[a-zA-Z]{2,}')
ALLOWED_TECH_TERMS = {
    'AI', 'AGI', 'ASI', 'LLM', 'RL', 'RLHF', 'API', 'DNA',
    'CPU', 'GPU', 'TOE', 'VR', 'MOE', 'NPC',
}


def is_acronym_token(word):
    """Recognize standard uppercase acronyms/technical terms without a closed per-essay whitelist."""
    return word.upper() in ALLOWED_TECH_TERMS or (word.isupper() and 2 <= len(word) <= 8)


def strip_link_targets(text):
    """Strip markdown link URLs so English post slugs do not skew prose language counts."""
    return re.sub(r'\]\([^)]*\)', ']', text)


def check_single_lang_text(text, lang):
    """Verify single-language header text matches lang ('zh' or 'en') without bilingual ' / ' split."""
    if ' / ' in text:
        return f"must not contain bilingual ' / ' split: '{text}'"
    has_zh = bool(ZH_CHAR_RE.search(text))
    has_en = bool(re.search(r'[a-zA-Z]', text))
    if lang == 'zh' and not has_zh:
        return f"must be in Chinese: '{text}'"
    if lang == 'en' and (has_zh or not has_en):
        return f"must be pure English without Chinese characters: '{text}'"
    return None


def check_bilingual_pair_text(text):
    """Verify bilingual header text pairs Chinese on the left and pure English on the right of ' / '."""
    if ' / ' not in text:
        return f"must separate Chinese and English with ' / ': '{text}'"
    zh_part, en_part = [p.strip() for p in text.split(' / ', 1)]
    if not ZH_CHAR_RE.search(zh_part) or ZH_CHAR_RE.search(en_part) or not re.search(r'[a-zA-Z]', en_part):
        return f"must pair Chinese on the left and English on the right of ' / ': '{text}'"
    return None


def check_link_anchor_lang(anchor, url, expected_lang):
    """Verify internal cross-link anchor matches expected language ('zh' or 'en')."""
    has_zh_anchor = bool(ZH_CHAR_RE.search(anchor))
    if expected_lang == 'zh':
        if not has_zh_anchor:
            words = re.findall(r'[a-zA-Z]+', anchor)
            if not words or not all(is_acronym_token(w) for w in words):
                return f"Chinese paragraph has English link anchor: '[{anchor}]({url})'"
        elif ' / ' in anchor or ('/' in anchor and re.search(r'\b[a-z]{2,}\b', anchor.split('/', 1)[1])):
            return f"Chinese paragraph has compound bilingual link anchor: '[{anchor}]({url})'"
    elif expected_lang == 'en' and has_zh_anchor:
        return f"English paragraph has Chinese link anchor: '[{anchor}]({url})'"
    return None


def diagram_is_zh(block):
    """Classify a Mermaid diagram as Chinese vs. English from its label text."""
    labels = re.findall(r'"([^"]*)"|\[([^\]"]+)\]|\|([^|\n]+)\|', block)
    flat = ' '.join(a or b or c for a, b, c in labels) or block
    zh_chars = len(ZH_CHAR_RE.findall(flat))
    en_words = len(EN_WORD_RE.findall(flat))
    return zh_chars > 0 and zh_chars >= en_words


def check_zh_diagram_subtitles(block):
    """Find residual English <br/> subtitle lines in a Chinese Mermaid diagram, allowing acronyms."""
    en_subs = re.findall(r'<br/>\s*([A-Za-z][A-Za-z0-9\s\-_/\'\.,:;]{2,})', block)
    disallowed = []
    for raw_sub in en_subs:
        s = raw_sub.strip()
        if not s:
            continue
        if re.fullmatch(r'[A-Z0-9][A-Z0-9/\-]{1,11}', s) or s.upper() in ALLOWED_TECH_TERMS:
            continue
        disallowed.append(s)
    return disallowed

def get_image_size(file_path):
    """Pure-Python image dimension extraction for JPEG and PNG without external dependencies."""
    try:
        from PIL import Image
        with Image.open(file_path) as img:
            return img.size
    except Exception:
        pass

    try:
        with open(file_path, 'rb') as f:
            data = f.read(24)
            if data.startswith(b'\x89PNG\r\n\x1a\n') and len(data) >= 24:
                w, h = struct.unpack('>II', data[16:24])
                return w, h
            elif data.startswith(b'\xff\xd8'):
                f.seek(2)
                while True:
                    marker_prefix = f.read(1)
                    while marker_prefix and marker_prefix != b'\xff':
                        marker_prefix = f.read(1)
                    if not marker_prefix:
                        return None
                    marker = f.read(1)
                    while marker == b'\xff':
                        marker = f.read(1)
                    if not marker:
                        return None
                    m = marker[0]
                    if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        f.read(3)  # len (2) + precision (1)
                        h, w = struct.unpack('>HH', f.read(4))
                        return w, h
                    elif m in (0xD9, 0xDA):
                        return None
                    else:
                        len_bytes = f.read(2)
                        if len(len_bytes) < 2:
                            return None
                        l = struct.unpack('>H', len_bytes)[0]
                        f.seek(l - 2, 1)
    except Exception:
        pass
    return None

def find_target_file(arg):
    root = Path(__file__).resolve().parent.parent
    posts_dir = root / 'content' / 'posts'

    if arg:
        p = Path(arg)
        if p.is_file():
            return p
        if (posts_dir / f"{arg}.md").is_file():
            return posts_dir / f"{arg}.md"
        if (posts_dir / arg).is_file():
            return posts_dir / arg
        sys.exit(f"Error: Target post file '{arg}' not found.")

    # Auto-detect newest post in content/posts
    md_files = [f for f in posts_dir.glob('*.md') if f.name != 'README.md']
    if not md_files:
        sys.exit("Error: No markdown posts found in content/posts.")
    md_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    return md_files[0]

def audit_post(file_path, allow_lists=False, walkthrough_path=None):
    root = Path(__file__).resolve().parent.parent
    posts_dir = root / 'content' / 'posts'

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.splitlines()
    resolved_path = file_path.resolve()
    is_work_draft = (
        resolved_path.name in ('en.md', 'zh.md')
        and resolved_path.parent.parent == (root / 'work').resolve()
    )
    draft_lang = resolved_path.stem if is_work_draft else None
    slug = resolved_path.parent.name if is_work_draft else file_path.stem

    clean_prose_raw = re.sub(r'```.*?```', '', content, flags=re.DOTALL)
    has_zh_body = bool(ZH_CHAR_RE.search(clean_prose_raw))
    en_paragraphs = [
        p for p in clean_prose_raw.split('\n\n')
        if len(p.strip()) > 80
        and not p.strip().startswith(('#', '|', '*', '-'))
        and len(re.findall(r'[a-zA-Z]', strip_link_targets(p))) > 0.7 * len(strip_link_targets(p).strip())
    ]
    has_en_prose = len(en_paragraphs) >= 3
    first_line_strip = lines[0].strip() if lines else ""
    has_bilingual_marker = ' / ' in first_line_strip or any(
        ' / ' in ln for ln in lines[1:30] if ln.strip().startswith(('*', '## ', '### '))
    )
    is_bilingual_post = (not is_work_draft) and (
        has_bilingual_marker or (has_zh_body and has_en_prose)
    )

    warnings = []
    errors = []
    passes = []

    print("=" * 70)
    print(f"POST AUDIT: {file_path.name}")
    print(f"Location:   {file_path}")
    print("=" * 70)

    # 1. Title and subtitle separation audit
    title_sub_clean = True
    if lines:
        first_line = lines[0].strip()
        if not first_line.startswith('# '):
            errors.append(f"Post must start with '# <Title>' on line 1. Found: '{first_line[:50]}'")
            title_sub_clean = False
        else:
            title_text = first_line[2:].strip()
            # Flag compound subtitle delimiters in the title
            delim_match = re.search(r'[：:]|\s+[-—–—]{1,2}\s+', title_text)
            if delim_match:
                errors.append(
                    f"Compound subtitle delimiter '{delim_match.group().strip() or delim_match.group()}' found in title: '{title_text}'. "
                    f"Rule: Main title must be concise and punchy without compound colons or dashes. Move explanatory clauses to Line 3 subtitle."
                )
                title_sub_clean = False

            # Check title language mode: single-language work drafts vs. bilingual published posts
            if is_work_draft:
                title_err = check_single_lang_text(title_text, draft_lang)
                if title_err:
                    errors.append(f"Single-language work draft ({file_path.name}) title {title_err}")
                    title_sub_clean = False
            elif is_bilingual_post:
                if ' / ' not in title_text:
                    errors.append(f"Bilingual title must separate Chinese and English titles with ' / ': '{title_text}'")
                    title_sub_clean = False
                else:
                    title_err = check_bilingual_pair_text(title_text)
                    if title_err:
                        errors.append(f"Bilingual title {title_err}")
                        title_sub_clean = False

        # Subtitle check (Line 3 or first non-empty line after title)
        sub_line_idx = -1
        for idx in range(1, min(len(lines), 10)):
            if lines[idx].strip():
                sub_line_idx = idx
                break

        if sub_line_idx == -1:
            errors.append("Missing subtitle. Expected single-line italic subtitle on Line 3.")
            title_sub_clean = False
        else:
            sub_line = lines[sub_line_idx].strip()
            if sub_line_idx != 2:
                warnings.append(f"Subtitle is on Line {sub_line_idx + 1}; expected Line 3 immediately after an empty Line 2.")

            # Must be explicit single-line italic
            is_italic = bool(re.match(r'^(\*|_)[^*_]+(\*|_)$', sub_line))
            if not is_italic:
                errors.append(
                    f"Subtitle must be an explicit single-line italic string (`*<Subtitle>*`). Found: '{sub_line[:60]}...'"
                )
                title_sub_clean = False
            else:
                clean_sub = re.sub(r'^[*_]+|[*_]+$', '', sub_line).strip()
                if is_work_draft:
                    sub_err = check_single_lang_text(clean_sub, draft_lang)
                    if sub_err:
                        errors.append(f"Single-language work draft ({file_path.name}) subtitle {sub_err}")
                        title_sub_clean = False
                elif is_bilingual_post:
                    if ' / ' not in clean_sub:
                        errors.append(f"Bilingual subtitle must separate Chinese and English subtitles with ' / ': '{clean_sub}'")
                        title_sub_clean = False
                    else:
                        sub_err = check_bilingual_pair_text(clean_sub)
                        if sub_err:
                            errors.append(f"Bilingual subtitle {sub_err}")
                            title_sub_clean = False

                # Check for bloated wall-of-text synopsis in subtitle
                # Length (140-160 chars) is a default reference, not a strict rule: report it as an advisory.
                if len(clean_sub) > 160:
                    warnings.append(
                        f"Subtitle length ({len(clean_sub)} chars) exceeds the 140–160-char default reference (not a strict rule). "
                        f"Advisory: a subtitle is one concise sentence of essence; length serves clarity and doesn't replace it."
                    )

                # Check for multi-sentence synopsis in subtitle
                parts = clean_sub.split('/')
                has_multi_sentence = False
                for part in parts:
                    p_text = part.strip()
                    # If Chinese part has internal period '。'
                    if re.search(r'。[^$]', p_text):
                        has_multi_sentence = True
                    # If English part has internal period followed by space and capital letter (ignoring abbreviations)
                    clean_en = re.sub(r'\b(?:vs|e\.g|i\.e|etc|dr|mr|ms)\.', '', p_text, flags=re.IGNORECASE)
                    if re.search(r'\.\s+[A-Z]', clean_en):
                        has_multi_sentence = True
                if has_multi_sentence:
                    errors.append(
                        f"Subtitle contains multiple sentences: '{clean_sub}'. "
                        f"Rule: Subtitle must be a single concise sentence; narrative arguments belong in the lead prose."
                    )
                    title_sub_clean = False

            # Check lead prose starts after subtitle
            lead_idx = -1
            for idx in range(sub_line_idx + 1, min(len(lines), sub_line_idx + 5)):
                if lines[idx].strip():
                    lead_idx = idx
                    break
            if lead_idx != -1:
                lead_line = lines[lead_idx].strip()
                if lead_line.startswith('#'):
                    errors.append("Missing lead prose: Heading encountered immediately after subtitle. Expected 2–4 sentences of narrative lead.")
                    title_sub_clean = False
                elif lead_line.startswith(('```', '-', '*', '>')):
                    warnings.append(f"Lead starts with non-prose line: '{lead_line[:40]}'. Lead should be narrative prose.")

        if title_sub_clean:
            passes.append("Title and subtitle separation check (clean `# Title` without delimiters, single-sentence `*Subtitle*` on Line 3)")

    # 2. Banned words audit. A word is barred where the prose itself uses it to describe or
    # evaluate; naming a prevailing take in its own terms is allowed. No script can tell
    # the two apart, so each hit is an advisory shown in context for the writer to judge.
    # For '绝不', exclude cross-word boundary collisions where '绝' closes '拒绝' or '杜绝'.
    banned_hits = []
    for word in BANNED_WORDS:
        pat = r'(?<![拒杜])绝不' if word == '绝不' else re.escape(word)
        for m in re.finditer(pat, content):
            ctx = content[max(0, m.start() - 12):m.end() + 8].replace('\n', ' ')
            banned_hits.append(f"「{ctx}」")

    if banned_hits:
        warnings.append(f"Banned-list words ({len(banned_hits)}): allowed only where they name the object, not where the prose describes or evaluates with them: " + ' '.join(banned_hits))
    else:
        passes.append("Banned vocabulary check (0 prohibited terms)")

    # Owner's post-draft re-read for claims made from nowhere: a signal listed in context, never a verdict.
    prose = re.sub(r'\]\([^)]*\)', ']', content)  # link targets are slugs, not claims
    probe_hits = [f"「{prose[max(0, m.start() - 12):m.end() + 8]}」".replace('\n', ' ')
                  for p in ['真实', '真的', r'(?i)\breal\b', r'(?i)\bindeed\b', r'(?i)the world has']
                  for m in re.finditer(p, prose)]
    if probe_hits:
        warnings.append(f"View-from-nowhere probes ({len(probe_hits)}): re-read each in context: " + ' '.join(probe_hits))

    # Contextual advisory for English absolute linguistic decorations implying a view from nowhere
    # (strip markdown links and Mermaid CSS style lines so target post H1 anchors and CSS are not flagged).
    if draft_lang != 'zh':
        en_decor_prose = re.sub(r'\[[^\]]*\]\([^)]*\)', '', content)
        en_decor_prose = '\n'.join(
            ln for ln in en_decor_prose.splitlines()
            if not ln.strip().startswith('style ')
        )
        en_abs_hits = [
            f"「{en_decor_prose[max(0, m.start() - 14):m.end() + 14].replace(chr(10), ' ')}」"
            for m in EN_ABS_RE.finditer(en_decor_prose)
        ]
        if en_abs_hits:
            warnings.append(
                f"English absolute-decoration advisories ({len(en_abs_hits)}): re-read each in context; drop ungrounded absolutist framing in new/edited prose unless naming an analyzed object (do not swap in an identical synonym or open DELTA for pre-existing stylistic modifiers without an ontological inversion): "
                + ' '.join(en_abs_hits)
            )
        else:
            passes.append("English absolute-decoration check (0 decorative absolutes)")

    # 2. LaTeX dollar audit
    # A $ opening or closing LaTeX math; a currency sign ($ followed by a digit) is not one
    dollar_count = len(re.findall(r'\$(?!\d)', content))
    if dollar_count > 0:
        errors.append(f"Raw LaTeX dollar signs detected ({dollar_count} occurrences). Use clean Unicode math symbols.")
    else:
        passes.append("Mathematical notation check (0 LaTeX $ delimiters)")

    # 3. Absolute URL check
    abs_matches = re.findall(r'https?://(?:powerpig99\.github\.io/not-a-toe)/posts/([a-zA-Z0-9_-]+)/?', content)
    if abs_matches:
        errors.append(f"Hardcoded absolute site URLs found for: {abs_matches}. Internal links MUST be relative: [title](../slug/).")
    else:
        passes.append("Link locality check (no hardcoded absolute site URLs)")

    # Prohibit any fake/hallucinated domain in post content
    fake_domains = re.findall(r'https?://(?:www\.)?not-?a-?toe\.(?:org|com|net|io|ai|xyz)', content, re.IGNORECASE)
    if fake_domains:
        errors.append(f"Prohibited fake/hallucinated site domain detected ({fake_domains}). Canonical site is https://powerpig99.github.io/not-a-toe/; internal links MUST be relative: [title](../slug/).")

    # 4. Cross-links resolution & target H1 anchor comparison
    rel_links = re.findall(r'\[([^\]]+)\]\(\.\./([a-zA-Z0-9_-]+)/?(?:#[^)]*)?\)', content)
    missing_links = []
    anchor_h1_mismatches = []
    for anchor, target_slug in rel_links:
        target_path = posts_dir / f"{target_slug}.md"
        if not target_path.is_file():
            missing_links.append((anchor, target_slug))
        else:
            try:
                with open(target_path, 'r', encoding='utf-8') as tf:
                    target_first = tf.readline().strip()
                if target_first.startswith('# ') and ' / ' in target_first:
                    t_zh, t_en = [part.strip() for part in target_first[2:].split(' / ', 1)]
                    norm_anchor = re.sub(r'\s+', ' ', anchor.strip())
                    is_zh_anchor = (draft_lang == 'zh') if is_work_draft else bool(ZH_CHAR_RE.search(norm_anchor))
                    expected = re.sub(r'\s+', ' ', t_zh if is_zh_anchor else t_en)
                    if norm_anchor != expected:
                        anchor_h1_mismatches.append(f"[{norm_anchor}](../{target_slug}/) vs H1 '{expected}'")
            except Exception:
                pass

    if missing_links:
        errors.append(f"Broken relative cross-links (missing targets): {missing_links}")
    else:
        passes.append(f"Relative cross-links check ({len(rel_links)} links resolved cleanly)")

    if anchor_h1_mismatches:
        warnings.append(
            f"Link-anchor vs. target H1 advisories ({len(anchor_h1_mismatches)}): "
            + "; ".join(anchor_h1_mismatches)
        )

    # 5. List items outside Mermaid
    in_mermaid = False
    list_lines = []
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith('```mermaid'):
            in_mermaid = True
        elif in_mermaid and stripped.startswith('```'):
            in_mermaid = False
        elif not in_mermaid:
            if re.match(r'^\s*([0-9]+\.|\*|-)\s+', line):
                list_lines.append((idx, line.strip()))

    if list_lines:
        msg = f"List syntax detected outside Mermaid ({len(list_lines)} lines). Advisory: prose is the default; keep a list only where its structure carries meaning prose would blur."
        if allow_lists:
            warnings.append(f"{msg} [ALLOWED via --allow-lists]")
        else:
            warnings.append(f"{msg}\n    Examples: " + "; ".join([f"L{l[0]}: {l[1][:50]}" for l in list_lines[:4]]))
    else:
        passes.append("Prose structure check (0 bulleted/numbered lists outside Mermaid)")

    # 6. Mermaid dark theme, vertical flow & language/layout separation
    mermaid_blocks = re.findall(r'```mermaid(.*?)```', content, re.DOTALL)
    if mermaid_blocks:
        semantic_strokes = {'#3fb950', '#f85149', '#d29922', '#58a6ff', '#a371f7'}
        unformatted_diagrams = []
        non_semantic_diagrams = []
        for i, block in enumerate(mermaid_blocks, 1):
            has_subgraph_style = 'fill:#161b22' in block
            has_node_style = 'fill:#0d1117' in block
            if not (has_subgraph_style and has_node_style):
                unformatted_diagrams.append(i)
            bad_strokes = []
            for raw_line in block.splitlines():
                s = raw_line.strip()
                if s.startswith('style ') and ('fill:#161b22' in s or 'fill:#0d1117' in s):
                    m = re.search(r'stroke:(#[0-9a-fA-F]{6})\b', s)
                    stroke_hex = m.group(1).lower() if m else None
                    if stroke_hex not in semantic_strokes:
                        bad_strokes.append(stroke_hex or 'missing')
            if bad_strokes:
                non_semantic_diagrams.append(f"#{i} ({', '.join(sorted(set(bad_strokes)))})")

        if unformatted_diagrams:
            errors.append(f"Mermaid diagrams missing historical dark-theme inline styles (#161b22, #0d1117): Diagrams {unformatted_diagrams} of {len(mermaid_blocks)}")
        if non_semantic_diagrams:
            errors.append(
                "Mermaid diagrams with non-semantic stroke color on dark-palette style lines "
                f"(expected stroke in {sorted(semantic_strokes)}): Diagrams {', '.join(non_semantic_diagrams)} of {len(mermaid_blocks)}"
            )
        if not unformatted_diagrams and not non_semantic_diagrams:
            passes.append(f"Mermaid styling check ({len(mermaid_blocks)} diagrams adhere to historical dark palette & semantic strokes)")

        # Strictly vertical layout check (prevent horizontal side-by-side subgraphs)
        horizontal_layout_issues = []
        for idx, block in enumerate(mermaid_blocks, 1):
            if re.search(r'\bgraph\s+LR\b', block, re.IGNORECASE):
                horizontal_layout_issues.append(f"Diagram {idx} uses horizontal flow ('graph LR'). Rule: use strictly vertical 'graph TD' / 'flowchart TD'.")

            # Check for root-level direction TB/TD (outside subgraphs) which renders an orphaned node
            first_subgraph = re.search(r'\bsubgraph\b', block)
            if first_subgraph:
                pre_subgraph = block[:first_subgraph.start()]
                if re.search(r'^\s*direction\s+T[BD]\b', pre_subgraph, re.MULTILINE):
                    horizontal_layout_issues.append(f"Diagram {idx} has root-level 'direction TB' outside subgraphs, causing Mermaid to render an orphaned box labeled 'direction'. Move 'direction TB' inside subgraph blocks.")

            subgraphs = re.findall(r'\bsubgraph\s+([A-Za-z0-9_-]+)', block)
            if len(subgraphs) >= 2:
                if 'direction TB' not in block and 'direction TD' not in block:
                    horizontal_layout_issues.append(f"Diagram {idx} has {len(subgraphs)} subgraphs but lacks 'direction TB'. Subgraphs must enforce vertical node flow.")

                has_inter_subgraph_edge = bool(re.search(r'==+>|-->|-\.->', re.split(r'(?m)^\s*end\s*$', block)[-1])) or bool(re.search(r'==+>', block))
                if not has_inter_subgraph_edge:
                    horizontal_layout_issues.append(f"Diagram {idx} has {len(subgraphs)} disconnected subgraphs without vertical connecting arrow (e.g. UpperNode ==> LowerNode), which causes horizontal side-by-side layout.")

        if horizontal_layout_issues:
            errors.append(f"Mermaid horizontal layout violations: {'; '.join(horizontal_layout_issues)}")
        else:
            passes.append(f"Mermaid vertical layout check ({len(mermaid_blocks)} diagrams adhere to strictly vertical mobile-friendly top-down flow)")
    else:
        passes.append("Mermaid check (no diagrams in this post)")

    # Collect ## / ### headings outside fenced code blocks
    heading_lines = []
    in_fence = False
    for ln in lines:
        if ln.strip().startswith('```'):
            in_fence = not in_fence
            continue
        if not in_fence and (ln.startswith('## ') or ln.startswith('### ')):
            heading_lines.append(ln.strip())

    if is_work_draft:
        # Single-language work draft checks (work/<slug>/{en,zh}.md)
        bad_headings = []
        for h in heading_lines:
            h_body = h.split(' ', 1)[1].strip()
            h_err = check_single_lang_text(h_body, draft_lang)
            if h_err:
                bad_headings.append(f"'{h}' ({h_err})")
        if bad_headings:
            errors.append(f"Heading language issues in work draft ({file_path.name}): {'; '.join(bad_headings[:5])}")
        elif heading_lines:
            passes.append(f"Single-language heading check ({len(heading_lines)} {draft_lang.upper()} headings without bilingual ' / ' split)")

        prose_lang_issues = []
        link_lang_issues = []
        for p in clean_prose_raw.split('\n\n'):
            p_str = p.strip()
            if not p_str or p_str.startswith(('#', '*', '---', '***', '>', '![', '|')):
                continue
            p_scan = strip_link_targets(p_str)
            zh_chars = len(ZH_CHAR_RE.findall(p_scan))
            en_words = len(EN_WORD_RE.findall(p_scan))
            if draft_lang == 'zh':
                if zh_chars == 0 and en_words >= 3:
                    prose_lang_issues.append(f"untranslated English paragraph in zh.md: '{p_str[:60]}...'")
                elif en_words > zh_chars * 2 and en_words >= 8:
                    prose_lang_issues.append(f"English-dominated paragraph in zh.md: '{p_str[:60]}...'")
            elif draft_lang == 'en' and zh_chars > 0:
                prose_lang_issues.append(f"Chinese characters found in en.md paragraph: '{p_str[:60]}...'")

            for anchor, url in re.findall(r'\[([^\]]+)\]\(([^)]+)\)', p_str):
                if not (url.startswith('../') or url.startswith('./') or url.startswith('/posts/')):
                    continue
                issue = check_link_anchor_lang(anchor, url, draft_lang)
                if issue:
                    link_lang_issues.append(issue)

        if prose_lang_issues:
            errors.append(f"Single-language prose separation issues in {file_path.name}: {'; '.join(prose_lang_issues[:5])}")
        else:
            passes.append(f"Single-language prose check ({draft_lang.upper()} prose only)")

        if link_lang_issues:
            errors.append(f"Link anchor language separation issues in {file_path.name}: {'; '.join(link_lang_issues[:5])}")
        else:
            passes.append(f"Link anchor language separation check ({draft_lang.upper()} links only)")

        if mermaid_blocks:
            diagram_lang_errors = []
            diagram_lang_warnings = []
            for idx, block in enumerate(mermaid_blocks, 1):
                if draft_lang == 'zh':
                    if not ZH_CHAR_RE.search(block):
                        diagram_lang_errors.append(f"Diagram {idx} in zh.md contains no Chinese labels (untranslated English diagram)")
                    else:
                        disallowed = check_zh_diagram_subtitles(block)
                        if disallowed:
                            diagram_lang_warnings.append(f"Diagram {idx} (Chinese) has residual English subtitles: {disallowed[:3]}")
                elif draft_lang == 'en' and ZH_CHAR_RE.search(block):
                    diagram_lang_errors.append(f"Diagram {idx} in en.md contains Chinese characters")

            if diagram_lang_errors:
                errors.append(f"Diagram language separation errors in {file_path.name}: {'; '.join(diagram_lang_errors)}")
            if diagram_lang_warnings:
                warnings.append(f"Strict language separation in diagrams ('中文的归中文，英文的归英文'): {'; '.join(diagram_lang_warnings)}")
            if not diagram_lang_errors and not diagram_lang_warnings:
                passes.append(f"Strict language separation in diagrams ({len(mermaid_blocks)} {draft_lang.upper()} draft diagram(s))")

    elif is_bilingual_post:
        if not has_en_prose:
            errors.append("Bilingual post has bilingual title/headings but lacks English prose paragraphs.")
        else:
            passes.append("Bilingual prose check (both Chinese and English prose present)")

        # Check for split-half language segregation headings
        split_half_headings = re.findall(r'^##\s+(?:English\s+Version|English\s+Translation|英文版|英文翻译)\b', content, re.IGNORECASE | re.MULTILINE)
        if split_half_headings:
            errors.append(f"Split-half bilingual segregation detected ({split_half_headings}). Standard rule: interleave sections with unified '## CN / EN' headings with alternating CN and EN paragraphs.")

        # Check that ## / ### headings in bilingual posts are unified bilingual headings
        h2_headings = [h for h in heading_lines if h.startswith('## ')]
        if h2_headings:
            pure_zh_h2 = [h for h in h2_headings if ' / ' not in h and ZH_CHAR_RE.search(h)]
            pure_en_h2 = [h for h in h2_headings if ' / ' not in h and not ZH_CHAR_RE.search(h) and EN_WORD_RE.search(h)]
            if pure_zh_h2 and pure_en_h2:
                errors.append(f"Split-half bilingual heading segregation detected: found {len(pure_zh_h2)} pure Chinese headings and {len(pure_en_h2)} pure English headings. Standard rule: unify headings as '## 一、 中文 / 1. English' with alternating CN and EN paragraphs.")
        bad_bilingual_headings = []
        for h in heading_lines:
            h_body = h.split(' ', 1)[1].strip()
            h_err = check_bilingual_pair_text(h_body)
            if h_err:
                bad_bilingual_headings.append(f"'{h}' ({h_err})")
        if bad_bilingual_headings:
            errors.append(f"Bilingual heading symmetry issues: {'; '.join(bad_bilingual_headings[:5])}")

        # Check for alternating paragraphs (prevent monolithic language blocks)
        prose_paragraphs = []
        for p in clean_prose_raw.split('\n\n'):
            p_str = p.strip()
            if not p_str or p_str.startswith(('#', '*', '---', '***')):
                continue
            p_scan = strip_link_targets(p_str)
            has_zh = bool(ZH_CHAR_RE.search(p_scan))
            has_en = bool(EN_WORD_RE.search(p_scan))
            if has_zh and not has_en:
                prose_paragraphs.append('ZH')
            elif has_en and not has_zh:
                prose_paragraphs.append('EN')
            elif has_zh and has_en:
                zh_chars = len(ZH_CHAR_RE.findall(p_scan))
                en_words = len(EN_WORD_RE.findall(p_scan))
                if zh_chars > en_words * 2:
                    prose_paragraphs.append('ZH')
                elif en_words > zh_chars * 2:
                    prose_paragraphs.append('EN')

        max_zh_run = 0
        max_en_run = 0
        current_zh_run = 0
        current_en_run = 0
        for lang in prose_paragraphs:
            if lang == 'ZH':
                current_zh_run += 1
                current_en_run = 0
                if current_zh_run > max_zh_run:
                    max_zh_run = current_zh_run
            elif lang == 'EN':
                current_en_run += 1
                current_zh_run = 0
                if current_en_run > max_en_run:
                    max_en_run = current_en_run

        if max_zh_run > 4 or max_en_run > 4:
            warnings.append(f"Monolithic language cluster detected (max consecutive ZH paragraphs: {max_zh_run}, EN: {max_en_run}). Standard rule: alternate Chinese and English paragraph-by-paragraph.")
        else:
            passes.append(f"Alternating bilingual paragraph layout check passed (consecutive max ZH: {max_zh_run}, EN: {max_en_run})")

        # Check link anchor language separation ("中文段落用中文链接，英文段落用英文链接")
        link_lang_issues = []
        for p in clean_prose_raw.split('\n\n'):
            p_str = p.strip()
            if not p_str or p_str.startswith(('#', '*', '---', '***', '>')):
                continue
            p_scan = strip_link_targets(p_str)
            zh_chars = len(ZH_CHAR_RE.findall(p_scan))
            en_words = len(EN_WORD_RE.findall(p_scan))
            is_zh_p = zh_chars > en_words
            is_en_p = en_words > zh_chars * 2

            for anchor, url in re.findall(r'\[([^\]]+)\]\(([^)]+)\)', p_str):
                if not (url.startswith('../') or url.startswith('./') or url.startswith('/posts/')):
                    continue
                if is_zh_p:
                    issue = check_link_anchor_lang(anchor, url, 'zh')
                    if issue:
                        link_lang_issues.append(issue)
                elif is_en_p:
                    issue = check_link_anchor_lang(anchor, url, 'en')
                    if issue:
                        link_lang_issues.append(issue)

        if link_lang_issues:
            errors.append(f"Link anchor language separation issues detected: {'; '.join(link_lang_issues[:5])}. Rule: Translate link titles into Chinese for Chinese paragraphs, use English for English paragraphs ('中文的归中文，英文的归英文').")
        else:
            passes.append("Link anchor language separation check (Chinese links in Chinese paragraphs, English links in English paragraphs)")

        if mermaid_blocks:
            if len(mermaid_blocks) % 2 != 0:
                warnings.append(f"Bilingual diagram count is odd ({len(mermaid_blocks)}). Ensure every Chinese diagram has its exact English parallel counterpart.")
            else:
                passes.append(f"Bilingual diagram parallelism ({len(mermaid_blocks) // 2} paired diagrams)")

            # Check strict language separation in diagrams ("中文的归中文，英文的归英文")
            diagram_lang_issues = []
            for idx, block in enumerate(mermaid_blocks, 1):
                if diagram_is_zh(block):
                    disallowed = check_zh_diagram_subtitles(block)
                    if disallowed:
                        diagram_lang_issues.append(f"Diagram {idx} (Chinese) has residual English subtitles: {disallowed[:3]}")
                elif ZH_CHAR_RE.search(block):
                    diagram_lang_issues.append(f"Diagram {idx} (English) contains Chinese characters")

            if diagram_lang_issues:
                warnings.append(f"Strict language separation in diagrams ('中文的归中文，英文的归英文'): {'; '.join(diagram_lang_issues)}")
            else:
                passes.append("Strict language separation in diagrams (pure Chinese in Chinese diagrams, pure English in English diagrams)")

            # Check diagrams attached to corresponding language contents (prevent stacked bilingual diagrams & enforce strict interleaving)
            # Rule: CN Paragraph -> CN Diagram -> EN Paragraph -> EN Diagram
            mermaid_matches = list(re.finditer(r'```mermaid\s*\n(.*?)\n```', content, re.DOTALL))
            diagram_interleaving_issues = []
            for i in range(len(mermaid_matches) - 1):
                m1, m2 = mermaid_matches[i], mermaid_matches[i + 1]
                m1_zh = diagram_is_zh(m1.group(1))
                m2_zh = diagram_is_zh(m2.group(1))
                intervening = strip_link_targets(content[m1.end():m2.start()].strip())
                if m1_zh and not m2_zh:
                    en_words = len(EN_WORD_RE.findall(intervening))
                    if en_words < 15:
                        diagram_interleaving_issues.append(
                            f"Diagram {i+1} (Chinese) and Diagram {i+2} (English) are stacked consecutively with insufficient intervening English prose ({en_words} words). "
                            f"Rule: Schematics must not be stacked together. Attach diagrams to corresponding language contents (CN Paragraph -> CN Diagram -> EN Paragraph -> EN Diagram)."
                        )
                elif not m1_zh and m2_zh:
                    zh_chars = len(ZH_CHAR_RE.findall(intervening))
                    if zh_chars < 15:
                        diagram_interleaving_issues.append(
                            f"Diagram {i+1} (English) and Diagram {i+2} (Chinese) are stacked consecutively with insufficient intervening Chinese prose ({zh_chars} chars)."
                        )

            for idx, match in enumerate(mermaid_matches, 1):
                block = match.group(1)
                is_zh_diagram = diagram_is_zh(block)
                pre_content = content[:match.start()].strip()
                pre_paragraphs = [p.strip() for p in pre_content.split('\n\n') if p.strip()]
                pre_prose = None
                for p in reversed(pre_paragraphs):
                    if not p.startswith(('#', '```', '---', '***')):
                        pre_prose = p
                        break

                if pre_prose:
                    pre_scan = strip_link_targets(pre_prose)
                    zh_chars = len(ZH_CHAR_RE.findall(pre_scan))
                    en_words = len(EN_WORD_RE.findall(pre_scan))
                    is_pre_zh = zh_chars > en_words
                    is_pre_en = en_words > zh_chars * 2

                    if is_zh_diagram and is_pre_en:
                        diagram_interleaving_issues.append(
                            f"Diagram {idx} (Chinese) is immediately preceded by an English prose paragraph. "
                            f"Rule: Schematics must immediately follow the prose they illustrate (CN Paragraph -> CN Diagram -> EN Paragraph -> EN Diagram)."
                        )
                    elif not is_zh_diagram and is_pre_zh:
                        diagram_interleaving_issues.append(
                            f"Diagram {idx} (English) is immediately preceded by a Chinese prose paragraph. "
                            f"Rule: Schematics must immediately follow the prose they illustrate (CN Paragraph -> CN Diagram -> EN Paragraph -> EN Diagram)."
                        )

                if is_zh_diagram:
                    post_content = content[match.end():].strip()
                    post_paragraphs = [p.strip() for p in post_content.split('\n\n') if p.strip()]
                    post_prose = None
                    for p in post_paragraphs:
                        if not p.startswith(('#', '```', '---', '***')):
                            post_prose = p
                            break
                    if post_prose:
                        post_scan = strip_link_targets(post_prose)
                        zh_chars = len(ZH_CHAR_RE.findall(post_scan))
                        en_words = len(EN_WORD_RE.findall(post_scan))
                        is_post_zh = zh_chars > en_words
                        if is_post_zh:
                            diagram_interleaving_issues.append(
                                f"Diagram {idx} (Chinese) is followed by a Chinese prose paragraph instead of its parallel English prose paragraph. "
                                f"Rule: CN Paragraph -> CN Diagram -> EN Paragraph -> EN Diagram."
                            )

            if diagram_interleaving_issues:
                errors.append(f"Diagram interleaving issues detected: {'; '.join(diagram_interleaving_issues)}")
            else:
                passes.append("Bilingual diagram interleaving check (diagrams attached to corresponding language contents: CN Paragraph -> CN Diagram -> EN Paragraph -> EN Diagram)")

    # 7. Walkthrough copy check (if walkthrough provided or discovered; skipped on work/<slug>/{en,zh}.md drafts unless --walkthrough is explicit)
    explicit_walkthrough = bool(walkthrough_path)
    if not walkthrough_path and not is_work_draft:
        brain_base = Path("/Users/jingliang/.gemini/antigravity/brain")
        active_walkthrough = brain_base / "f0e7480f-958a-4183-80da-595bc3ad23df" / "walkthrough.md"
        if active_walkthrough.is_file():
            walkthrough_path = active_walkthrough
        elif brain_base.is_dir():
            candidates = sorted(brain_base.glob("*/walkthrough.md"), key=lambda p: p.stat().st_mtime, reverse=True)
            if candidates:
                walkthrough_path = candidates[0]

    if walkthrough_path and Path(walkthrough_path).is_file():
        with open(walkthrough_path, 'r', encoding='utf-8') as wf:
            w_content = wf.read()

        # If walkthrough was auto-discovered, verify it actually belongs to this post
        expected_canonical_url = f"https://powerpig99.github.io/not-a-toe/posts/{slug}/"
        if not explicit_walkthrough and expected_canonical_url not in w_content:
            w_content = None

        if w_content:
            # Verify that Walkthrough header contains the canonical live post URL
            expected_canonical_url = f"https://powerpig99.github.io/not-a-toe/posts/{slug}/"
            top_header_text = w_content[:600]
            if expected_canonical_url not in top_header_text:
                warnings.append(f"Walkthrough header missing clickable canonical live URL ({expected_canonical_url}) immediately under title.")
            else:
                passes.append("Walkthrough header canonical URL check (clickable link present at top)")

            # Strictly prohibit any fake/hallucinated domain in walkthrough
            fake_walkthrough_domains = re.findall(r'https?://(?:www\.)?not-?a-?toe\.(?:org|com|net|io|ai|xyz)', w_content, re.IGNORECASE)
            if fake_walkthrough_domains:
                errors.append(f"Fake/hallucinated domain detected in walkthrough ({fake_walkthrough_domains}). Canonical site is strictly: https://powerpig99.github.io/not-a-toe/")

    if is_work_draft:
        passes.append(
            f"Work-draft mode (work/{slug}/{file_path.name}): publication checks (cover art, book placement, walkthrough) deferred to Stage 3 `audit-post.py {slug}`"
        )
    else:
        # 9. Companion Cover Art audit
        covers_dir = root / 'assets' / 'covers'
        cover_extensions = ['.jpg', '.png', '.webp']
        found_cover = None
        for ext in cover_extensions:
            candidate = covers_dir / f"{slug}{ext}"
            if candidate.is_file():
                found_cover = candidate
                break

        if not found_cover:
            errors.append(f"Missing companion cover image: expected assets/covers/{slug}.jpg (or .png/.webp). Every post must have an installed cover art.")
        else:
            file_size = found_cover.stat().st_size
            if file_size == 0:
                errors.append(f"Cover art file is 0 bytes (empty): assets/covers/{found_cover.name}")
            else:
                file_size_kb = file_size / 1024
                dim = get_image_size(found_cover)
                dim_str = f"{dim[0]}x{dim[1]}" if dim else "unknown dimensions"

                if file_size > 350 * 1024:
                    errors.append(
                        f"Cover image file size ({file_size_kb:.1f} KB) exceeds the 350 KB limit: "
                        f"compress assets/covers/{found_cover.name} (target <= 300 KB, width <= 1344, JPEG quality=85) "
                        f"to prevent GitHub Pages syncing_files deployment timeouts."
                    )

                # Aspect ratio & dimension gate
                if dim:
                    w, h = dim
                    ratio = w / h
                    if w > 1344:
                        errors.append(
                            f"Cover image width ({w}x{h}) exceeds the 1344px limit: "
                            f"resize assets/covers/{found_cover.name} to 1344x576 (21:9) or width <= 1344."
                        )
                    elif w < 1000 or h < 400:
                        warnings.append(f"Cover image resolution ({w}x{h}) is lower than standard. Recommended: 1344x576 (21:9) or 1280x576 (20:9).")
                    if not (1.7 <= ratio <= 2.5):
                        warnings.append(f"Cover image aspect ratio ({ratio:.2f}:1) deviates from ultra-wide landscape standard (21:9 ~ 2.33:1 or 20:9 ~ 2.22:1).")

                # STYLES.md registration check
                styles_file = covers_dir / 'STYLES.md'
                if styles_file.is_file():
                    styles_text = styles_file.read_text(encoding='utf-8')
                    if slug not in styles_text:
                        warnings.append(f"Cover for '{slug}' is not yet registered in assets/covers/STYLES.md. Please document its style family and inventory entry.")
                    else:
                        passes.append("Cover art registered in STYLES.md")

                passes.append(f"Companion cover art check (assets/covers/{found_cover.name} present, {file_size_kb:.1f} KB, {dim_str})")

        # 10. Live book placement (content/book/*.md is the only home of book structure)
        book_dir = root / 'content' / 'book'
        if book_dir.is_dir():
            import importlib.util
            spec = importlib.util.spec_from_file_location('audit_book', root / 'scripts' / 'audit-book.py')
            audit_book = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(audit_book)
            slugs = set(audit_book.post_slugs())
            b_errors, b_warnings = [], []
            placement, per_part = audit_book.audit_parts(audit_book.part_order(), slugs, b_errors, b_warnings)
            if slug not in placement:
                errors.append(f"Post is not placed in the live book: add `[<title>](../../posts/{slug}/)` to the '## 篇目 / Essays' list of exactly one content/book/<part>.md (then run python3 scripts/audit-book.py).")
            else:
                part = placement[slug]
                passes.append(f"Book placement: part `{part}` (position {per_part[part].index(slug) + 1}/{len(per_part[part])})")
                _, _, _, linked = audit_book.audit_index(slugs, [], [])
                if slug in linked:
                    passes.append("Book Index of Premises links this post")
                else:
                    warnings.append("No Index of Premises entry links this post yet: add or extend entries in content/book/index-of-premises.md for each figure, theory, or concept it substantively dissects.")

    # Report results
    print("\n[PASSED INVARIANTS]")
    for p in passes:
        print(f"  ✓ {p}")

    if warnings:
        print("\n[CONTEXTUAL WARNINGS / DRIFT ADVISORIES]")
        for w in warnings:
            print(f"  ⚠ {w}")

    if errors:
        print("\n[CRITICAL VIOLATIONS]")
        for e in errors:
            print(f"  ✗ {e}")
        print("\nResult: FAILED (violations must be resolved or explicitly overridden).")
        return False, len(warnings)
    else:
        if warnings:
            print("\nResult: PASSED WITH ADVISORIES (verify intentionality of exceptions).")
        else:
            print("\nResult: CLEAN PASS (fully aligned with standard invariants).")
        return True, len(warnings)

def main():
    parser = argparse.ArgumentParser(description="Audit post against authoring invariants to prevent workflow drift.")
    parser.add_argument(
        "posts",
        nargs="*",
        metavar="post",
        help="Post slug(s) or markdown file path(s) (defaults to latest modified post).",
    )
    parser.add_argument("--allow-lists", action="store_true", help="Acknowledge list formatting as an intentional exception.")
    parser.add_argument("--walkthrough", help="Path to walkthrough.md to verify multi-platform copy.")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors.")

    args = parser.parse_args()
    targets = args.posts or [None]
    if len(targets) > 1 and args.walkthrough:
        print("Error: --walkthrough belongs to a single waking post and cannot be combined with multiple targets.", file=sys.stderr)
        sys.exit(1)

    total_failures = 0
    total_warnings = 0
    for post_arg in targets:
        target = find_target_file(post_arg)
        success, warning_count = audit_post(target, allow_lists=args.allow_lists, walkthrough_path=args.walkthrough)
        if not success:
            total_failures += 1
        total_warnings += warning_count

    if total_failures > 0 or (args.strict and total_warnings > 0):
        sys.exit(1)
    sys.exit(0)

if __name__ == '__main__':
    main()
