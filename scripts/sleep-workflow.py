#!/usr/bin/env python3
"""
Tier 1 Antigravity `run_workflow` dispatcher for `/sleep` (`not-a-toe`).

Executes inside Antigravity's `run_workflow` Python runtime where `agent`,
`parallel`, `phase`, `log`, and `args` are provided as workflow globals.
Crystallizes `/sleep`'s deterministic outer control loop into `Tier 1` Python
while keeping all ontological judgments in fresh isolated `Tier 2`
`drafter-<sha8>`, `translator-<sha8>`, and `recap-<sha8>` contexts:

  0. Guard already-complete `work/wave.md` cursors and auto-refresh unstarted
     stale origin SHAs (leaving `--clean-sleep` strictly for post-`/deep-sleep`
     + `/recap` closeout).
  1. Node `0` (`_plan-consolidation`, Stage 1 `Drafter`, `Prior = {N_1..N_k}`).
  2. Post-Node-`0` `project-posts-graph.mjs` + `catalog.md` -> fresh
     `_reverse-link-sweep` `Drafter` (`S_pre`), deterministic `L1` + `## Visited`
     recording in `work/wave.md`.
  3. Recursive prior-driven `DELTA` ripple (`L1 -> L2 -> ... -> Lk`) over
     `asyncio.Semaphore(W)` fresh `Drafter` -> `Translator` streamlines and
     deterministic Stage 3 assembly/audits/commit/push/deploy/HTTP-200 until
     `DELTA_k^propagates = ∅`.
  4. `_post-wave-sweep` (`catalog.md`, `interfaces.md`, `moved.md`) -> fresh
     `Drafter` (reopening through `S_post` if any candidate is `DELTA` until a
     round signs `NO_DELTA`).
  5. Conditional end-of-run `Recap` (guarded by the Outer-Anchor Guard) on
     confirmed problems/repairs, keeping completed `/sleep` workspaces intact on
     zero-fault runs for immediate Operator `/recap`.
"""

from __future__ import annotations

import asyncio
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(WORKSPACES[0]) if "WORKSPACES" in globals() and WORKSPACES else Path.cwd()
SITE_BASE = "https://powerpig99.github.io/not-a-toe"
POST_SLUG_PAT = r"[A-Za-z0-9][A-Za-z0-9_-]*"
BOOK_SURFACE_PAT = r"_book:[a-z0-9-]+"
ORIGIN_TOKEN_RE = re.compile(rf"({POST_SLUG_PAT})@([0-9a-fA-F]{{7,40}})\b")
RESTATER_SLUG_RE = re.compile(rf"({POST_SLUG_PAT}):\d+")
RESTATER_ENTRY_RE = re.compile(
    rf"(?<![A-Za-z0-9_-])`?({POST_SLUG_PAT}:(?:\d+(?:\s*[-–]\s*\d+)?)(?:\s*,\s*\d+(?:\s*[-–]\s*\d+)?)*)`?(\s*\(\s*new_claim\s*\))?"
)
SIGNOFF_META_PREFIX_PAT = r"(?:VERDICT:|SUMMARY:|DRAFTER:|HANDOFF_CONFIRMED:|TRANSLATOR:|STYLIST:|CRITIC:)"
VERDICT_LINE_RE = re.compile(
    r"^VERDICT:\s*(DELTA\s*\(\s*(?:terminal|propagates(?:\s*:\s*core)?)\s*\)|NO_DELTA)\s*\|\s*RESTATERS:\s*([^\n]+)$",
    flags=re.MULTILINE,
)

TRACKED_STAGE3_PATHS = (
    "content/posts/",
    "content/book/",
    "data/title-translations.json",
    "docs/posts.graph.json",
)
IGNORED_REPO_PREFIXES = (
    ".git",
    "work",
    "memory",
    "public",
    "studio",
    "drafts",
    ".claude",
    ".grok",
    "__pycache__",
)
PROTECTED_OUTER_ANCHOR_PATHS = (
    "scripts/audit-post.py",
    "scripts/audit-book.py",
    "scripts/check-signoffs.py",
    "scripts/interleave-post.py",
    "scripts/deep-sleep-workflow.py",
    "scripts/sleep-workflow.py",
    "AGENTS.md",
)
PROTECTED_OUTER_ANCHOR_PREFIXES = (
    "studio/kits/shared/checks/",
)

DRAFTER_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["PASS", "HOLD", "FAIL"]},
        "verdict": {"type": "string", "enum": ["DELTA", "NO_DELTA", "HOLD"]},
        "sha256": {"type": "string"},
        "log": {"type": "string"},
        "note": {"type": "string"},
    },
    "required": ["status", "verdict", "sha256", "log"],
}

SWEEP_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["PASS", "HOLD", "FAIL"]},
        "verdict": {"type": "string", "enum": ["DELTA", "NO_DELTA", "HOLD"]},
        "sha256": {"type": "string"},
        "log": {"type": "string"},
        "candidates": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "slug": {"type": "string"},
                    "priors": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Triggering prior tokens in 'slug@sha' format (bare slugs are also resolved).",
                    },
                    "reason": {"type": "string"},
                },
                "required": ["slug"],
            },
        },
        "note": {"type": "string"},
    },
    "required": ["status", "verdict", "sha256", "log"],
}

TRANSLATOR_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["PASS", "REOPEN_STAGE1", "FAIL", "HOLD"]},
        "sha256": {"type": "string"},
        "t_items": {"type": "integer"},
        "log": {"type": "string"},
        "note": {"type": "string"},
    },
    "required": ["status", "sha256", "log"],
}

RECAP_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["PASS", "OPEN_ISSUES"]},
        "open_issues": {"type": "integer"},
        "log": {"type": "string"},
        "modified_files": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": ["status", "open_issues", "log"],
}

CONVERGENCE_EVAL_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["PROCEED", "HOLD"]},
        "log": {"type": "string"},
        "summary": {"type": "string"},
        "drift_origin": {"type": "string"},
    },
    "required": ["verdict", "log", "summary"],
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def derive_concurrency(remaining: int) -> int:
    if remaining <= 4:
        return max(1, remaining)
    if remaining <= 20:
        return 6
    if remaining <= 60:
        return 8
    return 12


def tail_output(proc: subprocess.CompletedProcess[str], limit: int = 1200) -> str:
    combined = "\n".join(part for part in (proc.stdout.strip(), proc.stderr.strip()) if part)
    return combined[-limit:] if len(combined) > limit else combined


def summarize_gate_error(err: str, limit: int = 280) -> str:
    lines = [ln.strip() for ln in err.splitlines() if ln.strip()]
    if not lines:
        return "unknown error"
    header = lines[0].rstrip(":")
    focus = [
        ln for ln in lines[1:]
        if ln.startswith(("ERROR:", "✗", "ValueError:", "FileNotFoundError:"))
    ]
    body_lines = focus if focus else lines[1:]
    summary = f"{header}: {' | '.join(body_lines)}" if body_lines else header
    summary = re.sub(r"\s+", " ", summary).strip()
    if len(summary) > limit:
        return summary[: limit - 1].rstrip() + "…"
    return summary


_QUOTA_ERROR_RE = re.compile(
    r"ResourceExhausted|RESOURCE_EXHAUSTED|\bHTTP\s*429\b|\bcode\s*429\b|Individual quota reached|Quota exceeded",
    flags=re.IGNORECASE,
)


def is_quota_exhaustion_error(msg: str) -> bool:
    return bool(_QUOTA_ERROR_RE.search(msg or ""))


def cleanup_crashed_recap_stub(recap_log: str, exc: Exception, *, quota: bool, root: Path = ROOT) -> None:
    """Clear an orphaned STATUS: IN_PROGRESS lock stub after a Recap transport/agent crash."""
    p = root / recap_log
    if not p.is_file():
        return
    text = p.read_text(encoding="utf-8", errors="replace")
    has_confirmed = bool(re.search(r"^RECAP:\s*confirmed\b", text, flags=re.MULTILINE))
    has_in_progress = bool(re.search(r"^\s*STATUS:\s*IN_PROGRESS\b", text, flags=re.MULTILINE))
    if has_confirmed or not has_in_progress:
        return
    if quota:
        p.unlink(missing_ok=True)
        return
    p.write_text(
        f"# Recap Crash (`{recap_log}`)\n\n"
        f"- **Status:** `STATUS: OPEN_ISSUES` (`open_issues=1`)\n"
        f"- **Cause:** Recap subagent crashed before completion: `{type(exc).__name__}: {exc}`\n",
        encoding="utf-8",
    )


async def run_cmd(
    cmd: list[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    check: bool = False,
) -> subprocess.CompletedProcess[str]:
    proc = await asyncio.to_thread(
        subprocess.run,
        cmd,
        cwd=str(cwd or ROOT),
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
    )
    if check and proc.returncode != 0:
        detail = tail_output(proc) or f"exit code {proc.returncode}"
        raise RuntimeError(f"Command failed ({' '.join(cmd)}): {detail}")
    return proc


def check_charter_hashes(
    drafter_type: str,
    translator_type: str,
    recap_type: str,
    *,
    root: Path = ROOT,
) -> list[tuple[str, str, str]]:
    checks = [
        ("drafter", drafter_type, root / "docs" / "charters" / "drafter.md"),
        ("translator", translator_type, root / "docs" / "charters" / "translator.md"),
        ("recap", recap_type, root / "docs" / "charters" / "recap.md"),
    ]
    mismatches: list[tuple[str, str, str]] = []
    for role, type_name, path in checks:
        sha8 = sha256_file(path)[:8]
        if not type_name.endswith(f"-{sha8}"):
            mismatches.append((role, type_name, sha8))
    return mismatches


def normalize_repo_commit_paths(
    raw_paths: list[str] | None,
    *,
    root: Path = ROOT,
) -> tuple[list[str], list[str]]:
    root_norm = Path(os.path.normpath(str(root.expanduser())))
    if not root_norm.is_absolute():
        root_norm = Path(os.path.normpath(str(Path.cwd() / root_norm)))
    root_resolved = root.resolve()
    candidates: list[str] = []
    skipped: list[str] = []
    seen: set[str] = set()

    for raw in raw_paths or []:
        raw_str = str(raw).strip()
        if not raw_str:
            continue
        expanded = Path(raw_str).expanduser()
        cand_lex = expanded if expanded.is_absolute() else (root_norm / expanded)
        cand_norm = Path(os.path.normpath(str(cand_lex)))
        if cand_norm.is_relative_to(root_norm):
            rel = cand_norm.relative_to(root_norm).as_posix()
        elif cand_norm.is_relative_to(root_resolved):
            rel = cand_norm.relative_to(root_resolved).as_posix()
        else:
            skipped.append(raw_str)
            continue
        if not cand_norm.resolve().is_relative_to(root_resolved):
            skipped.append(raw_str)
            continue
        if rel in ("", ".") or any(
            rel == pref or rel.startswith(f"{pref}/") for pref in IGNORED_REPO_PREFIXES
        ):
            skipped.append(raw_str)
            continue
        if cand_norm.is_dir():
            skipped.append(raw_str)
            continue
        if rel not in seen:
            seen.add(rel)
            candidates.append(rel)

    return candidates, skipped


def _repo_rel_variants(raw_path: str, *, root: Path = ROOT) -> list[str]:
    raw_str = str(raw_path).strip().replace("\\", "/")
    if not raw_str:
        return []
    root_norm = Path(os.path.normpath(str(root.expanduser())))
    if not root_norm.is_absolute():
        root_norm = Path(os.path.normpath(str(Path.cwd() / root_norm)))
    root_resolved = root.resolve()
    expanded = Path(raw_str).expanduser()
    cand_lex = expanded if expanded.is_absolute() else (root_norm / expanded)
    cand_norm = Path(os.path.normpath(str(cand_lex)))
    variants: list[str] = []
    for base in (root_norm, root_resolved):
        if cand_norm.is_relative_to(base):
            rel = cand_norm.relative_to(base).as_posix()
            if rel not in ("", ".") and rel not in variants:
                variants.append(rel)
            break
    try:
        cand_resolved = cand_norm.resolve()
        if cand_resolved.is_relative_to(root_resolved):
            rel_res = cand_resolved.relative_to(root_resolved).as_posix()
            if rel_res not in ("", ".") and rel_res not in variants:
                variants.append(rel_res)
    except OSError:
        pass
    return variants


def match_protected_outer_anchor(raw_path: str, *, root: Path = ROOT) -> str | None:
    exact_set = set(PROTECTED_OUTER_ANCHOR_PATHS)
    exact_lower = {p.lower(): p for p in PROTECTED_OUTER_ANCHOR_PATHS}
    clean_prefixes = [p.rstrip("/") for p in PROTECTED_OUTER_ANCHOR_PREFIXES]
    clean_prefixes_lower = [p.lower() for p in clean_prefixes]

    for rel in _repo_rel_variants(raw_path, root=root):
        if rel in exact_set:
            return rel
        rel_lower = rel.lower()
        if rel_lower in exact_lower:
            return exact_lower[rel_lower]
        for pref, pref_lower in zip(clean_prefixes, clean_prefixes_lower):
            if rel == pref or rel.startswith(f"{pref}/"):
                return rel
            if rel_lower == pref_lower or rel_lower.startswith(f"{pref_lower}/"):
                return rel
    return None


def find_protected_outer_anchors(
    paths: list[str] | tuple[str, ...] | set[str] | None,
    *,
    root: Path = ROOT,
) -> list[str]:
    hits: set[str] = set()
    for raw in paths or ():
        matched = match_protected_outer_anchor(raw, root=root)
        if matched is not None:
            hits.add(matched)
    return sorted(hits)


def snapshot_protected_prefixes(
    *,
    root: Path = ROOT,
    prefixes: tuple[str, ...] = PROTECTED_OUTER_ANCHOR_PREFIXES,
) -> dict[str, str]:
    snap: dict[str, str] = {}
    for pref in prefixes:
        base = root / pref.rstrip("/")
        if not base.exists():
            continue
        if base.is_file():
            snap[base.relative_to(root).as_posix()] = sha256_file(base)
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
            for fname in sorted(filenames):
                if fname == ".DS_Store" or fname.endswith(".pyc"):
                    continue
                fpath = Path(dirpath) / fname
                if fpath.is_file():
                    snap[fpath.relative_to(root).as_posix()] = sha256_file(fpath)
    return snap


def diff_snapshots(before: dict[str, str], after: dict[str, str]) -> list[str]:
    return [
        rel
        for rel in sorted(set(before) | set(after))
        if before.get(rel) != after.get(rel)
    ]


def parse_porcelain_z_paths(stdout: str) -> list[str]:
    tokens = stdout.split("\0")
    paths: list[str] = []
    seen: set[str] = set()
    i = 0
    while i < len(tokens):
        entry = tokens[i]
        i += 1
        if not entry or len(entry) < 4 or entry[2] != " ":
            continue
        xy = entry[:2]
        dest = entry[3:]
        if dest and dest not in seen:
            seen.add(dest)
            paths.append(dest)
        if xy[0] in ("R", "C") or xy[1] in ("R", "C"):
            if i < len(tokens):
                orig = tokens[i]
                i += 1
                if orig and orig not in seen:
                    seen.add(orig)
                    paths.append(orig)
    return paths


def parse_nul_paths(stdout: str) -> list[str]:
    paths: list[str] = []
    seen: set[str] = set()
    for token in stdout.split("\0"):
        if token and token not in seen:
            seen.add(token)
            paths.append(token)
    return paths


def is_in_stage3_scope(rel_path: str) -> bool:
    rel = str(rel_path).strip().replace("\\", "/")
    if not rel or rel.startswith("/"):
        return False
    parts = Path(rel).parts
    if any(part in ("", ".", "..") for part in parts):
        return False
    norm = os.path.normpath(rel).replace("\\", "/")
    if norm != rel:
        return False
    for entry in TRACKED_STAGE3_PATHS:
        if entry.endswith("/"):
            if rel.startswith(entry) and len(rel) > len(entry):
                return True
        elif rel == entry:
            return True
    return False


async def list_staged_paths(*, root: Path = ROOT) -> list[str]:
    proc = await run_cmd(["git", "diff", "--cached", "--name-only", "-z"], cwd=root, check=True)
    return sorted(parse_nul_paths(proc.stdout))


async def snapshot_dirty_paths(*, root: Path = ROOT) -> set[str]:
    proc = await run_cmd(["git", "status", "--porcelain", "-z", "-uall"], cwd=root, check=True)
    return set(parse_porcelain_z_paths(proc.stdout))


_NON_FF_PUSH_RE = re.compile(
    r"non-fast-forward|fetch first|tip of your current branch is behind|"
    r"remote contains work that you do not have locally",
    flags=re.IGNORECASE,
)


def is_non_fast_forward_push_error(output: str) -> bool:
    return bool(_NON_FF_PUSH_RE.search(output or ""))


def _git_dir(root: Path) -> Path:
    dot_git = root / ".git"
    if dot_git.is_dir():
        return dot_git
    if dot_git.is_file():
        text = dot_git.read_text(encoding="utf-8", errors="replace").strip()
        if text.startswith("gitdir:"):
            raw = text.split(":", 1)[1].strip()
            p = Path(raw)
            return p if p.is_absolute() else (root / p).resolve()
    return dot_git


def _is_rebase_in_progress(root: Path) -> bool:
    gd = _git_dir(root)
    return (gd / "rebase-merge").exists() or (gd / "rebase-apply").exists()


async def push_with_bounded_rebase(
    *,
    root: Path = ROOT,
    remote: str = "origin",
    branch: str = "main",
    reverify_site: bool = True,
    label: str = "Stage 3",
) -> str:
    """Push `branch` to `remote`, running at most 1 bounded `git pull --rebase` on non-fast-forward rejection.

    If rebase succeeds cleanly OR only the derived `docs/posts.graph.json` conflicts
    (resolved via `node scripts/project-posts-graph.mjs`, `git add`, `git rebase --continue`),
    re-verifies `audit-book.py`, `build.mjs`, and `project-posts-graph.mjs` (amending
    `docs/posts.graph.json` if regenerated cleanly) before retrying `git push` once.
    Any authored-file conflict or rebase failure aborts via `git rebase --abort` and raises
    without force-pushing or touching user work. Returns the final short `HEAD` SHA.
    """
    push1 = await run_cmd(["git", "push", remote, branch], cwd=root, check=False)
    if push1.returncode == 0:
        return (await run_cmd(["git", "rev-parse", "--short", "HEAD"], cwd=root, check=True)).stdout.strip()

    push1_detail = tail_output(push1) or f"exit code {push1.returncode}"
    if not is_non_fast_forward_push_error(push1_detail):
        raise RuntimeError(f"Command failed (git push {remote} {branch}): {push1_detail}")

    if (_git_dir(root) / "index.lock").exists():
        raise RuntimeError(
            f"{label}: git push {remote} {branch} rejected (non-fast-forward) and .git/index.lock is present; halting cleanly"
        )

    if "log" in globals() and callable(globals()["log"]):
        log(f"{label}: git push {remote} {branch} rejected (non-fast-forward); executing bounded 1-shot git pull --rebase")

    rebase_env = {**os.environ, "GIT_EDITOR": "true"}
    pull = await run_cmd(["git", "pull", "--rebase", remote, branch], cwd=root, env=rebase_env, check=False)
    if pull.returncode != 0:
        resolved = False
        last_err = tail_output(pull) or f"exit code {pull.returncode}"
        for _ in range(3):
            if not _is_rebase_in_progress(root):
                break
            unmerged_proc = await run_cmd(
                ["git", "diff", "--name-only", "--diff-filter=U", "-z"],
                cwd=root,
                check=False,
            )
            unmerged = parse_nul_paths(unmerged_proc.stdout)
            if unmerged != ["docs/posts.graph.json"]:
                await run_cmd(["git", "rebase", "--abort"], cwd=root, check=False)
                conflict_desc = ", ".join(unmerged) if unmerged else "unknown/non-graph conflict"
                raise RuntimeError(
                    f"{label}: bounded 1-shot rebase aborted (git rebase --abort) due to conflict in {conflict_desc}: {last_err}"
                )
            proj = await run_cmd(["node", "scripts/project-posts-graph.mjs"], cwd=root, check=False)
            if proj.returncode != 0:
                await run_cmd(["git", "rebase", "--abort"], cwd=root, check=False)
                raise RuntimeError(
                    f"{label}: bounded 1-shot rebase aborted; project-posts-graph.mjs failed during docs/posts.graph.json conflict recovery: {tail_output(proj)}"
                )
            add_graph = await run_cmd(["git", "add", "--", "docs/posts.graph.json"], cwd=root, check=False)
            if add_graph.returncode != 0:
                await run_cmd(["git", "rebase", "--abort"], cwd=root, check=False)
                raise RuntimeError(
                    f"{label}: bounded 1-shot rebase aborted; git add docs/posts.graph.json failed: {tail_output(add_graph)}"
                )
            cont = await run_cmd(
                ["git", "-c", "core.editor=true", "rebase", "--continue"],
                cwd=root,
                env=rebase_env,
                check=False,
            )
            if cont.returncode == 0:
                resolved = True
                break
            last_err = tail_output(cont) or f"exit code {cont.returncode}"
        if not resolved:
            if _is_rebase_in_progress(root):
                await run_cmd(["git", "rebase", "--abort"], cwd=root, check=False)
            raise RuntimeError(
                f"{label}: bounded 1-shot git pull --rebase {remote} {branch} failed and was aborted cleanly: {last_err}"
            )

    if reverify_site:
        await run_cmd(["python3", "scripts/audit-book.py"], cwd=root, check=True)
        await run_cmd(["node", "build.mjs"], cwd=root, check=True)
        await run_cmd(["node", "scripts/project-posts-graph.mjs"], cwd=root, check=True)
        graph_status = await run_cmd(
            ["git", "status", "--porcelain", "-z", "--", "docs/posts.graph.json"],
            cwd=root,
            check=True,
        )
        if parse_porcelain_z_paths(graph_status.stdout):
            staged_now = await list_staged_paths(root=root)
            if staged_now:
                raise RuntimeError(
                    f"{label}: refusing to amend docs/posts.graph.json with unexpected staged entries: {', '.join(staged_now)}"
                )
            ahead_proc = await run_cmd(
                ["git", "rev-list", "--count", f"{remote}/{branch}..HEAD"],
                cwd=root,
                check=True,
            )
            ahead_count = int(ahead_proc.stdout.strip() or "0")
            await run_cmd(["git", "add", "--", "docs/posts.graph.json"], cwd=root, check=True)
            if ahead_count > 0:
                await run_cmd(["git", "commit", "--amend", "--no-edit"], cwd=root, check=True)
            else:
                await run_cmd(
                    ["git", "commit", "-m", "chore: refresh docs/posts.graph.json after rebase"],
                    cwd=root,
                    check=True,
                )

    push2 = await run_cmd(["git", "push", remote, branch], cwd=root, check=False)
    if push2.returncode != 0:
        detail2 = tail_output(push2) or f"exit code {push2.returncode}"
        raise RuntimeError(
            f"{label}: git push {remote} {branch} failed after bounded 1-shot rebase: {detail2}"
        )
    return (await run_cmd(["git", "rev-parse", "--short", "HEAD"], cwd=root, check=True)).stdout.strip()


async def prepare_stage3_git_snapshot(*, root: Path = ROOT) -> set[str]:
    staged = await list_staged_paths(root=root)
    if staged:
        raise RuntimeError(
            "Refusing Stage 3 assembly with pre-staged git index entries: "
            + ", ".join(staged)
        )
    return await snapshot_dirty_paths(root=root)


def compute_stage3_paths(
    delta_slugs: list[str],
    pre_dirty: set[str],
    post_dirty: set[str],
    *,
    root: Path = ROOT,
) -> list[str]:
    batch_targets = {
        (f"content/book/{slug[6:]}.md" if slug.startswith("_book:") else f"content/posts/{slug}.md")
        for slug in delta_slugs
    } | {"docs/posts.graph.json"}
    out_of_scope_targets = sorted(p for p in batch_targets if not is_in_stage3_scope(p))
    if out_of_scope_targets:
        raise RuntimeError("Stage 3 target(s) outside strict scope: " + ", ".join(out_of_scope_targets))
    newly_dirty_in_scope = {p for p in (post_dirty - pre_dirty) if is_in_stage3_scope(p)}
    return sorted(p for p in (batch_targets | newly_dirty_in_scope) if p in post_dirty)


async def stage_stage3_paths(
    delta_slugs: list[str],
    pre_dirty: set[str],
    *,
    root: Path = ROOT,
) -> list[str]:
    post_dirty = await snapshot_dirty_paths(root=root)
    stage_paths = compute_stage3_paths(delta_slugs, pre_dirty, post_dirty, root=root)
    pre_add_staged = await list_staged_paths(root=root)
    if pre_add_staged:
        raise RuntimeError("Refusing Stage 3 git add with unexpected staged entries: " + ", ".join(pre_add_staged))
    if not stage_paths:
        return []
    await run_cmd(["git", "add", "--", *stage_paths], cwd=root, check=True)
    actual_staged = await list_staged_paths(root=root)
    out_of_scope = [p for p in actual_staged if not is_in_stage3_scope(p)]
    if actual_staged != stage_paths or out_of_scope:
        await run_cmd(["git", "reset", "--quiet", "--", *stage_paths], cwd=root, check=False)
        raise RuntimeError(
            f"Stage 3 staged index mismatch: expected={stage_paths}, actual={actual_staged}, out_of_scope={out_of_scope}"
        )
    return stage_paths


async def detect_protected_outer_anchor_changes(
    reported_paths: list[str] | None = None,
    *,
    root: Path = ROOT,
    prefix_snapshot_before: dict[str, str] | None = None,
) -> list[str]:
    status_proc = await run_cmd(["git", "status", "--porcelain", "-z", "-uall"], cwd=root, check=True)
    candidates = parse_porcelain_z_paths(status_proc.stdout)
    if reported_paths:
        candidates.extend(reported_paths)
    if prefix_snapshot_before is not None:
        prefix_snapshot_after = snapshot_protected_prefixes(root=root)
        candidates.extend(diff_snapshots(prefix_snapshot_before, prefix_snapshot_after))
    return find_protected_outer_anchors(candidates, root=root)


async def filter_dirty_repo_commit_paths(
    raw_paths: list[str] | None,
    *,
    root: Path = ROOT,
) -> tuple[list[str], list[str]]:
    candidates, skipped = normalize_repo_commit_paths(raw_paths, root=root)
    if not candidates:
        return [], skipped
    status_proc = await run_cmd(
        ["git", "status", "--porcelain", "-z", "-uall", "--", *candidates],
        cwd=root,
        check=True,
    )
    dirty_set = set(parse_porcelain_z_paths(status_proc.stdout))
    dirty_paths = [rel for rel in candidates if rel in dirty_set]
    return dirty_paths, skipped


# --- work/wave.md deterministic parsing and updates ---


def format_origins(origins: list[tuple[str, str]]) -> str:
    return ", ".join(f"{slug}@{sha}" for slug, sha in origins)


def parse_origins_from_wave(wave_text: str) -> list[tuple[str, str]]:
    origins: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for m in re.finditer(r"^-\s+N:\s*(.+)$", wave_text, flags=re.MULTILINE):
        for om in ORIGIN_TOKEN_RE.finditer(m.group(1)):
            pair = (om.group(1), om.group(2).lower())
            if pair not in seen:
                seen.add(pair)
                origins.append(pair)
    return origins


def wave_matches_origins(expected_origins: list[tuple[str, str]], *, root: Path = ROOT) -> bool:
    wave_path = root / "work" / "wave.md"
    if not wave_path.is_file():
        return False
    current = parse_origins_from_wave(wave_path.read_text(encoding="utf-8"))
    return current == expected_origins


def parse_wave_sections(wave_text: str) -> tuple[list[str], list[tuple[str, list[str]]]]:
    """Split work/wave.md into (preamble_lines, [(heading_line, body_lines), ...])."""
    lines = wave_text.splitlines()
    preamble: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    cur_heading: str | None = None
    cur_body: list[str] = []
    for line in lines:
        if line.startswith("## "):
            if cur_heading is not None:
                while cur_body and not cur_body[-1].strip():
                    cur_body.pop()
                sections.append((cur_heading, cur_body))
            cur_heading = line
            cur_body = []
        else:
            if cur_heading is None:
                preamble.append(line)
            else:
                cur_body.append(line)
    if cur_heading is not None:
        while cur_body and not cur_body[-1].strip():
            cur_body.pop()
        sections.append((cur_heading, cur_body))
    while preamble and not preamble[-1].strip():
        preamble.pop()
    return preamble, sections


def render_wave_sections(preamble: list[str], sections: list[tuple[str, list[str]]]) -> str:
    chunks: list[str] = []
    pre_clean = list(preamble)
    while pre_clean and not pre_clean[-1].strip():
        pre_clean.pop()
    if pre_clean:
        chunks.append("\n".join(pre_clean))
    for heading, body in sections:
        body_clean = list(body)
        while body_clean and not body_clean[-1].strip():
            body_clean.pop()
        if body_clean:
            chunks.append(heading + "\n" + "\n".join(body_clean))
        else:
            chunks.append(heading)
    return "\n\n".join(chunks) + "\n"


def has_checked_sleep_items(wave_text: str) -> bool:
    _, sections = parse_wave_sections(wave_text)
    for heading, body in sections:
        if heading.startswith(("## Visited", "## Deep Sleep Batch")):
            continue
        for line in body:
            if re.match(r"^-\s+\[[xX]\]\s+", line):
                return True
    return False


def is_wave_item_checked(wave_text: str, item_name: str) -> bool:
    pat = re.compile(rf"^-\s+\[[xX]\]\s+(?:`{re.escape(item_name)}`|{re.escape(item_name)}(?=\s|$))")
    for line in wave_text.splitlines():
        if pat.match(line):
            return True
    return False


def is_sleep_wave_complete(wave_text: str) -> bool:
    if not (
        is_wave_item_checked(wave_text, "_plan-consolidation")
        and is_wave_item_checked(wave_text, "_reverse-link-sweep")
        and is_wave_item_checked(wave_text, "_post-wave-sweep")
    ):
        return False
    for lyr in parse_sleep_layers_from_wave(wave_text):
        for it in lyr["items"]:
            if not it["checked"] or it["hold"]:
                return False
    _, sections = parse_wave_sections(wave_text)
    for heading, body in sections:
        if heading.startswith("## Sleep Book Sync"):
            for line in body:
                if re.match(r"^-\s+\[(?:\s|HOLD[^\]]*)\]\s+", line):
                    return False
    return True


def collect_wave_commit_shas(wave_text: str) -> list[str]:
    shas: list[str] = []
    seen: set[str] = set()
    for _, sha in parse_origins_from_wave(wave_text):
        if sha not in seen:
            seen.add(sha)
            shas.append(sha)
    for lyr in parse_sleep_layers_from_wave(wave_text):
        for it in lyr["items"]:
            sha = it.get("delta_sha")
            if sha and sha not in seen:
                seen.add(sha)
                shas.append(sha)
    return shas


async def list_post_commits_after(
    exclude_shas: list[str],
    *,
    limit: int = 5,
    root: Path = ROOT,
) -> list[dict]:
    if not exclude_shas:
        return []
    cmd = [
        "git",
        "log",
        f"-n{limit}",
        "--format=__COMMIT__%h%x09%s",
        "--name-only",
        "HEAD",
        "--not",
        *exclude_shas,
        "--",
        "content/posts/*.md",
        ":(exclude)content/posts/README.md",
    ]
    proc = await run_cmd(cmd, cwd=root, check=False)
    if proc.returncode != 0 or not proc.stdout.strip():
        return []
    commits: list[dict] = []
    cur: dict | None = None
    for raw in proc.stdout.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("__COMMIT__"):
            sha, _, subj = line[len("__COMMIT__") :].partition("\t")
            cur = {"sha": sha.lower(), "subject": subj, "slugs": []}
            commits.append(cur)
        elif cur is not None and line.startswith("content/posts/") and line.endswith(".md"):
            slug = Path(line).stem
            if slug not in cur["slugs"]:
                cur["slugs"].append(slug)
    return commits


async def find_stale_origins(
    origins: list[tuple[str, str]],
    *,
    exclude_shas: list[str] | None = None,
    root: Path = ROOT,
) -> list[dict]:
    stale: list[dict] = []
    for o_slug, o_sha in origins:
        not_refs = list(exclude_shas) if exclude_shas is not None else [o_sha]
        if o_sha not in not_refs:
            not_refs.append(o_sha)
        cmd = [
            "git",
            "log",
            "-n1",
            "--format=%h%x09%s",
            "HEAD",
            "--not",
            *not_refs,
            "--",
            f"content/posts/{o_slug}.md",
        ]
        proc = await run_cmd(cmd, cwd=root, check=False)
        if proc.returncode != 0 or not proc.stdout.strip():
            continue
        first_line = proc.stdout.strip().splitlines()[0]
        head_sha, _, subj = first_line.partition("\t")
        head_sha = head_sha.strip().lower()
        if head_sha:
            stale.append(
                {
                    "slug": o_slug,
                    "wave_sha": o_sha,
                    "head_sha": head_sha,
                    "subject": subj.strip(),
                }
            )
    return stale


def parse_sleep_layers_from_wave(wave_text: str) -> list[dict]:
    """Parse existing sleep layer sections (`## L<k>` and `## S_post...`) from work/wave.md."""
    _, sections = parse_wave_sections(wave_text)
    layers: list[dict] = []
    for heading, body in sections:
        m = re.match(r"^##\s+(L\d+|S_post(?:\s+r\d+)?)\b", heading)
        if not m:
            continue
        label = m.group(1)
        items: list[dict] = []
        for line in body:
            im = re.match(r"^-\s+\[([ xX]|HOLD[^\]]*)\]\s+`([^`]+)`(.*)$", line)
            if not im:
                continue
            status = im.group(1)
            slug = im.group(2).strip()
            tail = im.group(3)
            if slug.startswith("_"):
                continue
            priors = [f"{pm.group(1)}@{pm.group(2).lower()}" for pm in ORIGIN_TOKEN_RE.finditer(tail)]
            dm = re.search(r"\bDELTA\s+([0-9a-fA-F]{7,40})\b", tail)
            propagates_core = bool(re.search(r"\bpropagates\s*:\s*core\b", tail, flags=re.IGNORECASE))
            propagates = propagates_core or ("propagates" in tail.lower())
            items.append(
                {
                    "slug": slug,
                    "checked": status in ("x", "X"),
                    "hold": status.startswith("HOLD"),
                    "priors": priors,
                    "delta_sha": dm.group(1).lower() if dm else None,
                    "propagates": propagates,
                    "propagates_core": propagates_core,
                }
            )
        layers.append({"label": label, "items": items})
    return layers


def max_l_num_in_wave(wave_text: str) -> int:
    best = 0
    for h, _ in parse_wave_sections(wave_text)[1]:
        m = re.match(r"^##\s+L(\d+)\b", h)
        if m:
            best = max(best, int(m.group(1)))
    return best


def max_spost_round_in_wave(wave_text: str) -> int:
    best = 0
    for h, _ in parse_wave_sections(wave_text)[1]:
        if re.match(r"^##\s+S_post\s*\(", h):
            best = max(best, 1)
        else:
            m = re.match(r"^##\s+S_post\s+r(\d+)\b", h)
            if m:
                best = max(best, int(m.group(1)))
    return best


def ensure_wave_initialized(
    origins: list[tuple[str, str]],
    *,
    root: Path = ROOT,
) -> None:
    wave_path = root / "work" / "wave.md"
    wave_path.parent.mkdir(parents=True, exist_ok=True)
    origin_str = format_origins(origins)
    origin_slugs = [slug for slug, _ in origins]

    if not wave_path.is_file():
        preamble = [
            "# Sleep Consolidation Wave",
            "",
            f"- N: {origin_str}",
            "- Status: /sleep in progress",
        ]
        sections = [
            (
                f"## Sleep Wave (`{origin_str}`)",
                ["- [ ] `_plan-consolidation`", "- [ ] `_reverse-link-sweep`"],
            ),
            (
                f"## Visited ({len(origin_slugs)})",
                [f"- `{s}`" for s in origin_slugs],
            ),
        ]
        wave_path.write_text(render_wave_sections(preamble, sections), encoding="utf-8")
        return

    wave_text = wave_path.read_text(encoding="utf-8")
    existing_origins = parse_origins_from_wave(wave_text)
    preamble, sections = parse_wave_sections(wave_text)

    if existing_origins == origins:
        has_sleep_header = any(h.startswith("## Sleep Wave") for h, _ in sections)
        if not has_sleep_header:
            sleep_sec = (
                f"## Sleep Wave (`{origin_str}`)",
                ["- [ ] `_plan-consolidation`", "- [ ] `_reverse-link-sweep`"],
            )
            sections.insert(0, sleep_sec)
        # Always mark active /sleep in progress (replacing stale "ready for /sleep" or paused text)
        replaced_status = False
        for idx, ln in enumerate(preamble):
            if ln.startswith("- Status:"):
                preamble[idx] = "- Status: /sleep in progress"
                replaced_status = True
                break
        if not replaced_status:
            preamble.append("- Status: /sleep in progress")
        wave_path.write_text(render_wave_sections(preamble, sections), encoding="utf-8")
        union_visited_in_wave(origin_slugs, root=root)
        return

    # Re-anchor to new origin frontier, preserving prior Visited union only when an unfinished /deep-sleep tail exists
    has_deep_sleep_tail = any(h.startswith("## Deep Sleep Batch") for h, _ in sections)
    preserved_sections: list[tuple[str, list[str]]] = []
    for h, body in sections:
        if h.startswith("## Deep Sleep Batch") or (has_deep_sleep_tail and h.startswith("## Visited")):
            preserved_sections.append((h, body))
    if not any(h.startswith("## Visited") for h, _ in preserved_sections):
        preserved_sections.insert(0, ("## Visited (0)", []))

    new_preamble = [
        "# Sleep Consolidation Wave",
        "",
        f"- N: {origin_str}",
        "- Status: /sleep in progress",
    ]
    new_sections = [
        (
            f"## Sleep Wave (`{origin_str}`)",
            ["- [ ] `_plan-consolidation`", "- [ ] `_reverse-link-sweep`"],
        ),
        *preserved_sections,
    ]
    wave_path.write_text(render_wave_sections(new_preamble, new_sections), encoding="utf-8")
    union_visited_in_wave(origin_slugs, root=root)


def update_wave_status(status_text: str, *, root: Path = ROOT) -> None:
    wave_path = root / "work" / "wave.md"
    if not wave_path.is_file():
        return
    preamble, sections = parse_wave_sections(wave_path.read_text(encoding="utf-8"))
    replaced = False
    for idx, line in enumerate(preamble):
        if line.startswith("- Status:"):
            preamble[idx] = f"- Status: {status_text}"
            replaced = True
            break
    if not replaced:
        preamble.append(f"- Status: {status_text}")
    wave_path.write_text(render_wave_sections(preamble, sections), encoding="utf-8")


def union_visited_in_wave(new_slugs: list[str], *, root: Path = ROOT) -> list[str]:
    wave_path = root / "work" / "wave.md"
    if not wave_path.is_file():
        return []
    preamble, sections = parse_wave_sections(wave_path.read_text(encoding="utf-8"))
    vis_idx = next((i for i, (h, _) in enumerate(sections) if h.startswith("## Visited")), None)
    if vis_idx is None:
        sections.append(("## Visited (0)", []))
        vis_idx = len(sections) - 1

    _, body = sections[vis_idx]
    existing_ordered: list[str] = []
    existing_set: set[str] = set()
    for line in body:
        m = re.match(r"^-\s+`([^`]+)`", line.strip())
        if m:
            s = m.group(1).strip()
            if s not in existing_set:
                existing_set.add(s)
                existing_ordered.append(s)

    added: list[str] = []
    for s in new_slugs:
        if s and not s.startswith("_") and s not in existing_set:
            existing_set.add(s)
            existing_ordered.append(s)
            added.append(s)

    sections[vis_idx] = (
        f"## Visited ({len(existing_ordered)})",
        [f"- `{s}`" for s in existing_ordered],
    )
    wave_path.write_text(render_wave_sections(preamble, sections), encoding="utf-8")
    return added


def upsert_wave_checkbox(
    section_prefix: str,
    item_name: str,
    marker: str,
    suffix: str = "",
    *,
    root: Path = ROOT,
) -> None:
    wave_path = root / "work" / "wave.md"
    if not wave_path.is_file():
        return
    preamble, sections = parse_wave_sections(wave_path.read_text(encoding="utf-8"))
    target_idx = next((i for i, (h, _) in enumerate(sections) if h.startswith(section_prefix)), None)
    if target_idx is None:
        # Insert right before ## Visited
        vis_idx = next((i for i, (h, _) in enumerate(sections) if h.startswith("## Visited")), len(sections))
        sections.insert(vis_idx, (section_prefix, []))
        target_idx = vis_idx

    heading, body = sections[target_idx]
    item_pat = re.compile(rf"^-\s+\[[^\]]*\]\s+`{re.escape(item_name)}`(\s+\(Prior:\s*[^)]*\))?.*$")
    new_line = f"- [{marker}] `{item_name}`{suffix}"
    replaced = False
    for idx, line in enumerate(body):
        m_item = item_pat.match(line)
        if m_item:
            prior_part = m_item.group(1) or ""
            body[idx] = f"- [{marker}] `{item_name}`{'' if '(Prior:' in suffix else prior_part}{suffix}"
            replaced = True
            break
    if not replaced:
        body.append(new_line)
    sections[target_idx] = (heading, body)
    wave_path.write_text(render_wave_sections(preamble, sections), encoding="utf-8")


def append_layer_section(
    layer_label: str,
    nodes: list[dict],
    *,
    root: Path = ROOT,
) -> None:
    wave_path = root / "work" / "wave.md"
    if not wave_path.is_file():
        return
    preamble, sections = parse_wave_sections(wave_path.read_text(encoding="utf-8"))
    prefix = f"## {layer_label} ("
    if any(h.startswith(prefix) or h == f"## {layer_label}" for h, _ in sections):
        return
    body = [
        f"- [ ] `{node['slug']}` (Prior: {', '.join(f'`{p}`' for p in node['priors'])})"
        if node.get("priors")
        else f"- [ ] `{node['slug']}`"
        for node in nodes
    ]
    vis_idx = next((i for i, (h, _) in enumerate(sections) if h.startswith("## Visited")), len(sections))
    sections.insert(vis_idx, (f"## {layer_label} ({len(nodes)})", body))
    wave_path.write_text(render_wave_sections(preamble, sections), encoding="utf-8")


# --- Graph & restater helpers ---


def load_graph_maps(*, root: Path = ROOT) -> dict:
    graph_path = root / "docs" / "posts.graph.json"
    data = json.loads(graph_path.read_text(encoding="utf-8"))
    out_degree: dict[str, int] = {}
    in_degree: dict[str, int] = {}
    links_out: dict[str, list[str]] = {}
    links_in_sets: dict[str, set[str]] = {}
    all_posts: set[str] = set()

    for node in data.get("nodes", []):
        if node.get("kind") != "post":
            continue
        slug = node["slug"]
        all_posts.add(slug)
        out_degree[slug] = int(node.get("out_degree", len(node.get("links_out", []))))
        in_degree[slug] = int(node.get("in_degree", 0))
        links_out[slug] = list(node.get("links_out", []))
        links_in_sets.setdefault(slug, set())

    for edge in data.get("edges", []):
        if edge.get("rel") != "points_to":
            continue
        src = edge.get("from")
        dst = edge.get("to")
        if src in all_posts and dst in all_posts and src != dst:
            links_in_sets.setdefault(dst, set()).add(src)

    links_in = {slug: sorted(srcs) for slug, srcs in links_in_sets.items()}
    return {
        "all_posts": all_posts,
        "out_degree": out_degree,
        "in_degree": in_degree,
        "links_out": links_out,
        "links_in": links_in,
    }


def _safe_layer_tag(tag: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", tag.lower()) or "prev"


def _resolve_layer_notes_path(
    slug: str,
    *,
    src_layer_tag: str | None = None,
    prefer_live: bool = False,
    root: Path = ROOT,
) -> Path:
    live = root / "work" / slug / "notes.md"
    if src_layer_tag:
        arch = root / "work" / f"_{_safe_layer_tag(src_layer_tag)}-{slug}" / "notes.md"
        if prefer_live:
            if live.is_file():
                return live
            if arch.is_file():
                return arch
        elif arch.is_file():
            return arch
    return live


def _parse_locator_lines(loc: str) -> set[int]:
    """Expand `slug:L1,L2-L3` locator into 1-based pre-layer line numbers."""
    if ":" not in loc:
        return set()
    spec = loc.split(":", 1)[1]
    lines: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        m = re.match(r"^(\d+)(?:\s*[-–]\s*(\d+))?$", part)
        if not m:
            return set()
        start = int(m.group(1))
        end = int(m.group(2)) if m.group(2) else start
        if end < start or (end - start) > 500:
            return set()
        lines.update(range(start, end + 1))
    return lines


def _commit_modified_old_lines(
    commit_sha: str,
    rel_path: str,
    *,
    root: Path = ROOT,
) -> tuple[set[int], set[int]]:
    """Return (modified_old_lines, blank_old_lines) for `rel_path` in `commit_sha`."""
    sha = str(commit_sha or "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{7,40}", sha):
        return set(), set()
    diff_proc = subprocess.run(
        ["git", "-C", str(root), "diff", "-U0", f"{sha}^", sha, "--", rel_path],
        capture_output=True,
        text=True,
        check=False,
    )
    if diff_proc.returncode != 0:
        return set(), set()
    changed: set[int] = set()
    for o_start, o_cnt in re.findall(
        r"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@", diff_proc.stdout, flags=re.MULTILINE
    ):
        s = int(o_start)
        c = int(o_cnt) if o_cnt else 1
        if c == 0:
            changed.add(s)
        else:
            changed.update(range(s, s + c))
    blank_lines: set[int] = set()
    blob_proc = subprocess.run(
        ["git", "-C", str(root), "show", f"{sha}^:{rel_path}"],
        capture_output=True,
        check=False,
    )
    if blob_proc.returncode == 0 and blob_proc.stdout:
        for idx, ln in enumerate(blob_proc.stdout.decode("utf-8", errors="replace").splitlines(), 1):
            if not ln.strip():
                blank_lines.add(idx)
    return changed, blank_lines


def parse_restater_entries_from_notes(
    slug: str,
    *,
    src_layer_tag: str | None = None,
    prefer_live: bool = False,
    root: Path = ROOT,
) -> list[dict]:
    """Parse structured `(slug, loc, lines, is_new_claim)` entries from `VERDICT: ... | RESTATERS:`."""
    notes_path = _resolve_layer_notes_path(
        slug,
        src_layer_tag=src_layer_tag,
        prefer_live=prefer_live,
        root=root,
    )
    if not notes_path.is_file():
        return []
    text = notes_path.read_text(encoding="utf-8", errors="replace")
    matches = list(VERDICT_LINE_RE.finditer(text))
    if not matches:
        return []
    restaters_raw = matches[-1].group(2).strip()
    if restaters_raw.lower() in ("none", "`none`"):
        return []
    entries: list[dict] = []
    seen_locs: set[str] = set()
    for m in RESTATER_ENTRY_RE.finditer(restaters_raw):
        loc_clean = re.sub(r"\s+", "", m.group(1))
        if loc_clean in seen_locs:
            continue
        seen_locs.add(loc_clean)
        r_slug = loc_clean.split(":", 1)[0].removesuffix(".md")
        entries.append(
            {
                "slug": r_slug,
                "loc": loc_clean,
                "lines": sorted(_parse_locator_lines(loc_clean)),
                "is_new_claim": bool(m.group(2)),
            }
        )
    return entries


def parse_restater_slugs_from_notes(
    slug: str,
    *,
    src_layer_tag: str | None = None,
    root: Path = ROOT,
) -> list[str]:
    entries = parse_restater_entries_from_notes(slug, src_layer_tag=src_layer_tag, root=root)
    found: list[str] = []
    seen: set[str] = set()
    for ent in entries:
        s = ent["slug"]
        if s not in seen:
            seen.add(s)
            found.append(s)
    return found


def compute_next_layer(
    propagating: list[dict],
    graph_maps: dict,
    evaluated: set[tuple[str, str]],
    *,
    same_layer_deltas: dict[str, dict] | None = None,
    root: Path = ROOT,
    skipped_out: list[str] | None = None,
) -> list[dict]:
    """Compute canonical Lk pairs per docs/wave-refinement-plan.md §4.2 step 4.

    Option 2A strict-AND same-layer sibling co-movement filter:
    For non-core `DELTA (propagates)` parent `p`, skip restater `u` iff ALL FIVE hold:
      1. `u` shipped `DELTA` in the same layer commit `p_sha`;
      2. `p` and `u` shared at least one active `Prior` token in this layer;
      3. none of `p`'s `RESTATERS:` entries for `u` carries `(new_claim)`;
      4. `git diff -U0 <p_sha>^ <p_sha> -- content/posts/<u>.md` confirms every
         non-blank pre-layer line cited in `RESTATERS:` was already modified in `p_sha`;
      5. `p` did not move its core cut (`propagates_core` is False).
    """
    priors_by_u: dict[str, list[str]] = {}
    all_posts = graph_maps["all_posts"]
    diff_cache: dict[tuple[str, str], tuple[set[int], set[int]]] = {}

    for p_info in propagating:
        p = p_info["slug"]
        p_sha = p_info["commit_sha"]
        prior_tok = f"{p}@{p_sha}"
        p_priors = {str(x).lower() for x in (p_info.get("priors") or []) if x}
        if p_info.get("propagates_core"):
            candidates = set(graph_maps["links_out"].get(p, [])) | set(graph_maps["links_in"].get(p, []))
            for u in sorted(candidates):
                if u == p or u not in all_posts:
                    continue
                if (u, prior_tok) in evaluated:
                    continue
                priors_by_u.setdefault(u, [])
                if prior_tok not in priors_by_u[u]:
                    priors_by_u[u].append(prior_tok)
            continue

        entries = p_info.get("restater_entries")
        if entries is None:
            entries = [
                {"slug": s, "loc": s, "lines": [], "is_new_claim": False}
                for s in p_info.get("restater_slugs", [])
            ]
        by_u: dict[str, dict] = {}
        for ent in entries:
            u = ent.get("slug", "")
            if not u or u == p or u not in all_posts:
                continue
            bucket = by_u.setdefault(u, {"lines": set(), "has_new_claim": False, "has_unparsed_loc": False})
            ent_lines = set(ent.get("lines") or set())
            if ent_lines:
                bucket["lines"].update(ent_lines)
            else:
                bucket["has_unparsed_loc"] = True
            if ent.get("is_new_claim"):
                bucket["has_new_claim"] = True

        for u in sorted(by_u.keys()):
            if (u, prior_tok) in evaluated:
                continue
            meta = by_u[u]
            sib_info = (same_layer_deltas or {}).get(u)
            skip_co_moving = False
            if (
                sib_info
                and str(sib_info.get("commit_sha") or "").lower() == str(p_sha or "").lower()
                and not meta["has_new_claim"]
                and not meta["has_unparsed_loc"]
                and meta["lines"]
            ):
                u_priors = {str(x).lower() for x in (sib_info.get("priors") or []) if x}
                if p_priors and u_priors and (p_priors & u_priors):
                    cache_key = (str(p_sha).lower(), u)
                    if cache_key not in diff_cache:
                        diff_cache[cache_key] = _commit_modified_old_lines(
                            p_sha, f"content/posts/{u}.md", root=root
                        )
                    changed_old, blank_old = diff_cache[cache_key]
                    cited_nonblank = meta["lines"] - blank_old
                    if cited_nonblank and cited_nonblank.issubset(changed_old):
                        skip_co_moving = True
            if skip_co_moving:
                if skipped_out is not None:
                    skipped_out.append(f"{u}<-{p}@{p_sha}")
                continue
            priors_by_u.setdefault(u, [])
            if prior_tok not in priors_by_u[u]:
                priors_by_u[u].append(prior_tok)

    ordered_u = sorted(
        priors_by_u.keys(),
        key=lambda u: (-graph_maps["out_degree"].get(u, 0), u),
    )
    return [{"slug": u, "priors": priors_by_u[u]} for u in ordered_u]


SURPRISE_NON_DAMPING_MIN_NODES = 5
SURPRISE_RE_EVAL_RATIO = 0.50
SURPRISE_SLUG_RE_EVAL_COUNT = 3
SURPRISE_EXTENDED_HOP = 4
MAX_CONSECUTIVE_UNRESOLVED_SURPRISES = 2


def count_trailing_ripple_hops(existing_layers: list[dict]) -> int:
    """Count consecutive layers in the active ripple (resetting at the latest `S_post*` section)."""
    hops = 0
    for lyr in reversed(existing_layers):
        hops += 1
        if lyr["label"].startswith("S_post"):
            break
    return max(1, hops)


def detect_convergence_surprise(
    next_nodes: list[dict],
    *,
    cur_label: str,
    cur_node_count: int,
    next_label: str,
    next_hop: int,
    origin_slugs: list[str],
    slug_eval_counts: dict[str, int],
    extended_hop_cue: int = SURPRISE_EXTENDED_HOP,
) -> dict | None:
    """Detect structural convergence surprises as attention triggers (NOT yes/no halt laws).

    Returns a telemetry dict when the proposed layer departs from a decaying bounded
    ripple, prompting a cold read-only `/ontological-clarity` evaluation before dispatch.
    """
    if not next_nodes:
        return None
    origin_set = set(origin_slugs)
    next_slugs = [n["slug"] for n in next_nodes]
    next_count = len(next_slugs)
    origin_reentry = [s for s in next_slugs if s in origin_set]
    re_eval_slugs = [s for s in next_slugs if slug_eval_counts.get(s, 0) >= 1]
    re_eval_ratio = len(re_eval_slugs) / next_count
    cycling_slugs = {
        s: slug_eval_counts.get(s, 0) + 1
        for s in next_slugs
        if slug_eval_counts.get(s, 0) + 1 >= SURPRISE_SLUG_RE_EVAL_COUNT
    }

    cues: list[str] = []
    if origin_reentry:
        cues.append(f"origin_reentry({', '.join(origin_reentry)})")
    if next_hop >= 2 and next_count >= cur_node_count and next_count >= SURPRISE_NON_DAMPING_MIN_NODES:
        cues.append(
            f"non_damping_frontier(hop={next_hop}, {cur_label}={cur_node_count}->{next_label}={next_count})"
        )
    if cycling_slugs:
        sample = ", ".join(f"{s}:{c}x" for s, c in sorted(cycling_slugs.items())[:5])
        cues.append(f"slug_cycling(>={SURPRISE_SLUG_RE_EVAL_COUNT}x: {sample})")
    if next_count >= SURPRISE_NON_DAMPING_MIN_NODES and re_eval_ratio >= SURPRISE_RE_EVAL_RATIO:
        cues.append(
            f"re_eval_ratio({len(re_eval_slugs)}/{next_count}={re_eval_ratio:.1%} >= {SURPRISE_RE_EVAL_RATIO:.0%})"
        )
    if next_hop >= extended_hop_cue:
        cues.append(f"extended_chain_depth(hop={next_hop} >= {extended_hop_cue})")

    if not cues:
        return None
    return {
        "cur_label": cur_label,
        "cur_node_count": cur_node_count,
        "proposed_layer": next_label,
        "proposed_node_count": next_count,
        "next_hop": next_hop,
        "cues": cues,
        "origin_reentry": origin_reentry,
        "re_eval_count": len(re_eval_slugs),
        "re_eval_ratio": round(re_eval_ratio, 4),
        "cycling_slugs": cycling_slugs,
        "proposed_preview": [
            {"slug": n["slug"], "priors": n.get("priors", [])}
            for n in next_nodes[:20]
        ],
    }


def compute_post_sweep_diff_targets(
    origin_slugs: list[str],
    wave_deltas: list[str],
    prev_round_deltas: list[str],
    *,
    incremental: bool,
) -> list[str]:
    """Return ordered post slugs for `work/_post-wave-sweep/moved.md` (`origin_slugs + wave_deltas` in r1)."""
    raw = prev_round_deltas if incremental else (origin_slugs + wave_deltas)
    return list(dict.fromkeys(raw))


def retire_carry_over_after_l1(*, root: Path = ROOT) -> bool:
    """Archive `work/carry-over.md` into `work/_plan-consolidation/carry-over-consumed.md` after L1 settles."""
    src = root / "work" / "carry-over.md"
    if not src.is_file():
        return False
    dst_dir = root / "work" / "_plan-consolidation"
    dst_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst_dir / "carry-over-consumed.md"))
    return True


def _sweep_reasons_candidates(
    layer_label: str,
    *,
    root: Path = ROOT,
    for_write: bool = False,
) -> list[Path]:
    work_root = root / "work"
    if layer_label == "L1":
        return [work_root / "_reverse-link-sweep" / "sweep-reasons.json"]
    if layer_label == "S_post":
        if for_write:
            return [work_root / "_post-wave-sweep" / "sweep-reasons.json"]
        return [
            work_root / "_post-wave-sweep" / "sweep-reasons.json",
            work_root / "_post-wave-sweep-r1" / "sweep-reasons.json",
        ]
    m = re.fullmatch(r"S_post r(\d+)", layer_label)
    if m:
        if for_write:
            return [work_root / "_post-wave-sweep" / "sweep-reasons.json"]
        return [
            work_root / "_post-wave-sweep" / "sweep-reasons.json",
            work_root / f"_post-wave-sweep-r{m.group(1)}" / "sweep-reasons.json",
        ]
    return []


def prepare_post_sweep_dir(round_num: int, *, root: Path = ROOT) -> Path:
    """Prepare `work/_post-wave-sweep/` cleanly for `round_num`, clearing stale prior-wave round archives at r1."""
    work_root = root / "work"
    post_dir = work_root / "_post-wave-sweep"
    if round_num <= 1:
        shutil.rmtree(post_dir, ignore_errors=True)
        if work_root.is_dir():
            for old_arch in sorted(work_root.glob("_post-wave-sweep-r*")):
                if old_arch.is_dir() and not old_arch.is_symlink():
                    shutil.rmtree(old_arch, ignore_errors=True)
    else:
        arch_dir = work_root / f"_post-wave-sweep-r{round_num - 1}"
        if post_dir.is_dir() and not arch_dir.exists():
            shutil.move(str(post_dir), str(arch_dir))
        else:
            shutil.rmtree(post_dir, ignore_errors=True)
    post_dir.mkdir(parents=True, exist_ok=True)
    return post_dir


def save_sweep_reasons(
    layer_label: str,
    reasons: dict[str, str],
    *,
    root: Path = ROOT,
) -> Path | None:
    """Persist sweep trigger locators/reasons for `L1` (`S_pre`) or `S_post*` inside the sweep dir."""
    clean = {
        str(k).strip(): str(v).strip()
        for k, v in (reasons or {}).items()
        if str(k).strip() and str(v).strip()
    }
    targets = _sweep_reasons_candidates(layer_label, root=root, for_write=True)
    if not clean or not targets:
        return None
    out_path = targets[0]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"layer": layer_label, "reasons": clean}
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return out_path


def load_sweep_reasons(layer_label: str, *, root: Path = ROOT) -> dict[str, str]:
    """Load persisted sweep trigger locators/reasons matching `layer_label` (if any)."""
    for cand in _sweep_reasons_candidates(layer_label, root=root, for_write=False):
        if not cand.is_file():
            continue
        try:
            data = json.loads(cand.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        if "layer" in data and "reasons" in data:
            if data.get("layer") != layer_label or not isinstance(data.get("reasons"), dict):
                continue
            raw_map = data["reasons"]
        else:
            raw_map = data
        return {
            str(k).strip(): str(v).strip()
            for k, v in raw_map.items()
            if str(k).strip() and str(v).strip()
        }
    return {}


def build_pending_layer_nodes(
    lyr: dict,
    origin_tokens: list[str],
    *,
    root: Path = ROOT,
) -> list[dict]:
    """Build unchecked layer node payloads from `work/wave.md`, re-hydrating persisted `sweep_reason`s."""
    reasons = load_sweep_reasons(lyr["label"], root=root)
    return [
        {
            "slug": it["slug"],
            "priors": it["priors"] or list(origin_tokens),
            **({"sweep_reason": reasons[it["slug"]]} if it["slug"] in reasons else {}),
        }
        for it in lyr["items"]
        if not it["checked"] and not it["hold"]
    ]


def record_wave_outcome(
    slug: str,
    *,
    is_delta: bool,
    wave_deltas: list[str],
    wave_no_deltas: list[str],
) -> None:
    """Keep top-level `wave_deltas` and `wave_no_deltas` strictly disjoint across re-evaluated layers."""
    if is_delta:
        if slug not in wave_deltas:
            wave_deltas.append(slug)
        if slug in wave_no_deltas:
            wave_no_deltas.remove(slug)
    elif slug not in wave_no_deltas and slug not in wave_deltas:
        wave_no_deltas.append(slug)


async def write_surprise_input_report(
    primary_origin: str,
    origins: list[tuple[str, str]],
    surprise_info: dict,
    propagating_parents: list[dict],
    layers_summary: list[dict],
    *,
    cur_label: str,
    root: Path = ROOT,
) -> str:
    """Write concrete diff/notes evidence for a cold read-only convergence surprise evaluation."""
    next_label = surprise_info["proposed_layer"]
    safe_next = _safe_layer_tag(next_label)
    rel = f"work/_logs/sleep-{primary_origin}-surprise-{safe_next}-input.md"
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# Convergence Surprise Evidence (`{primary_origin}` before `{next_label}`)",
        "",
        f"- **Wave Origin(s) (`N`):** `{format_origins(origins)}`",
        f"- **Triggered Surprise Cue(s):** {'; '.join(surprise_info['cues'])}",
        f"- **Transition:** `{surprise_info['cur_label']}` (`{surprise_info['cur_node_count']}` nodes) -> proposed `{next_label}` (`{surprise_info['proposed_node_count']}` nodes, ripple hop `{surprise_info['next_hop']}`)",
        f"- **Re-evaluation Share:** `{surprise_info['re_eval_count']}/{surprise_info['proposed_node_count']}` (`{surprise_info['re_eval_ratio']:.1%}`)",
    ]
    if surprise_info["origin_reentry"]:
        lines.append(f"- **Origin Re-entry:** {', '.join(f'`{s}`' for s in surprise_info['origin_reentry'])}")
    if surprise_info["cycling_slugs"]:
        cyc = ", ".join(f"`{s}` ({c}x)" for s, c in sorted(surprise_info["cycling_slugs"].items()))
        lines.append(f"- **Cycling Slugs (`>={SURPRISE_SLUG_RE_EVAL_COUNT}x`):** {cyc}")

    if layers_summary:
        lines.extend(["", "## Layer Progression So Far", ""])
        for s3 in layers_summary:
            lines.append(
                f"- `{s3['layer']}` (`{s3['commit']}`): `delta={len(s3['delta_slugs'])}`, "
                f"`no_delta={len(s3['no_delta_slugs'])}`, `propagating={len(s3['propagating'])}`"
            )

    lines.extend(["", f"## Propagating Parents in `{cur_label}`", ""])
    commit_shas: list[str] = []
    parent_paths: list[str] = []
    for p_info in propagating_parents[:20]:
        pslug = p_info["slug"]
        psha = str(p_info.get("commit_sha") or "")
        if psha and psha not in commit_shas:
            commit_shas.append(psha)
        post_rel = f"content/posts/{pslug}.md"
        if post_rel not in parent_paths:
            parent_paths.append(post_rel)
        notes_path = _resolve_layer_notes_path(
            pslug,
            src_layer_tag=cur_label,
            prefer_live=True,
            root=root,
        )
        notes_rel = notes_path.relative_to(root).as_posix() if notes_path.is_file() else f"work/{pslug}/notes.md"
        summary_line = ""
        if notes_path.is_file():
            nt = notes_path.read_text(encoding="utf-8", errors="replace")
            sm = re.findall(r"^SUMMARY:\s*(.+)$", nt, flags=re.MULTILINE)
            if sm:
                summary_line = sm[-1].strip()
        r_cnt = len(p_info.get("restater_slugs") or [])
        mode = "propagates: core" if p_info.get("propagates_core") else f"propagates ({r_cnt} restaters)"
        lines.append(f"- `{pslug}@{psha}` ({mode}, `{notes_rel}`): {summary_line or '(see notes.md)'}")

    lines.extend(["", f"## Proposed `{next_label}` Preview (Not Yet Dispatched)", ""])
    for item in surprise_info["proposed_preview"]:
        lines.append(f"- `{item['slug']}` <- {', '.join(f'`{pr}`' for pr in item['priors'])}")

    if commit_shas and parent_paths:
        lines.extend(["", f"## Shipped Diff Excerpt from `{cur_label}`", ""])
        diff_chunks: list[str] = []
        for sha in commit_shas[:3]:
            proc = await run_cmd(
                ["git", "diff", "-U1", f"{sha}^", sha, "--", *parent_paths[:12]],
                cwd=root,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                diff_chunks.append(proc.stdout.strip())
        combined_diff = "\n\n".join(diff_chunks)
        if len(combined_diff) > 12000:
            combined_diff = combined_diff[:12000] + "\n... [truncated; inspect full commits via `git show <sha>`]"
        if combined_diff:
            lines.append("```diff")
            lines.append(combined_diff)
            lines.append("```")

    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return rel


async def evaluate_convergence_surprise(
    primary_origin: str,
    origins: list[tuple[str, str]],
    surprise_info: dict,
    propagating_parents: list[dict],
    layers_summary: list[dict],
    *,
    cur_label: str,
    consecutive_surprises: int,
    last_surprise_log: str | None,
    recap_type: str,
    agent_model: str,
    root: Path = ROOT,
) -> tuple[str, dict]:
    """Evaluate a structural convergence surprise under `/ontological-clarity`.

    First surprise in a ripple invokes ONE fresh cold read-only `recap-<sha8>` pass
    over the actual diffs and Origin `N` (`PROCEED` vs `HOLD`). A 2nd consecutive
    unresolved surprise in the same ripple escalates directly to `HOLD` without
    asking the finite model to self-certify indefinitely.
    """
    next_label = surprise_info["proposed_layer"]
    safe_next = _safe_layer_tag(next_label)
    eval_log_rel = f"work/_logs/sleep-{primary_origin}-surprise-{safe_next}.md"
    input_log_rel = await write_surprise_input_report(
        primary_origin,
        origins,
        surprise_info,
        propagating_parents,
        layers_summary,
        cur_label=cur_label,
        root=root,
    )

    if consecutive_surprises + 1 >= MAX_CONSECUTIVE_UNRESOLVED_SURPRISES:
        eval_path = root / eval_log_rel
        eval_path.parent.mkdir(parents=True, exist_ok=True)
        eval_path.write_text(
            f"# Convergence Surprise Hold (`{primary_origin}` before `{next_label}`)\n\n"
            f"- **Verdict:** `HOLD` (consecutive unresolved surprise #{consecutive_surprises + 1} >= {MAX_CONSECUTIVE_UNRESOLVED_SURPRISES} — escalated to Operator per `the-folded-self-image-and-the-bound-of-simulation`)\n"
            f"- **Previous Surprise Evaluation (`PROCEED`):** `{last_surprise_log or 'n/a'}`\n"
            f"- **Current Evidence File:** `{input_log_rel}`\n"
            f"- **Triggered Cue(s):** {'; '.join(surprise_info['cues'])}\n\n"
            "## Operator Next Step\n\n"
            "Inspect the previous `PROCEED` log and the current evidence file to decide whether a secondary ground overextended past `/ontological-clarity` and `N`, or whether a genuine corpus-wide shift belongs in `/deep-sleep` (or override explicitly with `ignore_convergence_gate=true`).\n",
            encoding="utf-8",
        )
        return "HOLD", {
            **surprise_info,
            "verdict": "HOLD",
            "reason": "consecutive_unresolved_surprise",
            "input_log": input_log_rel,
            "log": eval_log_rel,
            "previous_surprise_log": last_surprise_log,
            "summary": f"Escalated to Operator on consecutive unresolved surprise #{consecutive_surprises + 1} before {next_label}.",
        }

    origin_str = format_origins(origins)
    origin_paths = ", ".join(f"`content/posts/{slug}.md`" for slug, _ in origins)
    pre_dirty = await snapshot_dirty_paths(root=root)
    prompt = (
        f"Read-only mid-ripple `/sleep` convergence surprise evaluation before `{next_label}` in `{root}`.\n"
        f"- Wave Origin(s) (`N`): `{origin_str}` ({origin_paths})\n"
        f"- Concrete surprise evidence (cues, layer progression, parent summaries, shipped diffs, proposed `{next_label}` preview): `{input_log_rel}`\n"
        f"- Target evaluation output file (ONLY file you may write): `{eval_log_rel}`\n"
        f"- Read `/Users/jingliang/.gemini/config/plugins/ontological-clarity/skills/ontological-clarity/SKILL.md` first (*The Premise*, *Method: On failure or surprise*, *Self-Check*, *Renewal*), then read Wave Origin(s) `N`, `{input_log_rel}`, and any specific `{cur_label}` parent `notes.md` or `git show` hunks needed to trace the actual edits.\n"
        "- **STRICTLY READ-ONLY ON TRACKED FILES:** Do NOT modify any file under `content/`, `docs/`, `scripts/`, `AGENTS.md`, `work/wave.md`, or `~/.grok/skills/`. Do NOT write a `STATUS: IN_PROGRESS` stub or `RECAP: confirmed`.\n"
        f"- Apply `/ontological-clarity` (*On failure or surprise*): treat the structural cue strictly as a surprise to evaluate (never a blind yes/no law). Trace the actual shipped edits in `{cur_label}` and queued `{next_label}` pairs back to `/ontological-clarity` and Wave Origin `N`:\n"
        f"  - Return `verdict=\"PROCEED\"` ONLY if the edits in `{cur_label}` and queued `{next_label}` targets remain strictly anchored to `/ontological-clarity` and `N`'s bounded cut with zero secondary-ground hardening (e.g., genuine hub fan-out or a distinct orthogonal interface).\n"
        "  - Return `verdict=\"HOLD\"` if a shorthand has hardened into a secondary ground, drifted beyond `N`, collided with `/ontological-clarity` itself, or surfaced a genuine premise tension looping back onto Origin `N` (naming the exact `drift_origin` commit/slug/passage).\n"
        f"- Write your concise causal trace and verdict (`SURPRISE_EVAL: PROCEED` or `SURPRISE_EVAL: HOLD`) to `{eval_log_rel}`.\n"
        f"**Mandatory completion rule:** Call `finish` matching the schema (`verdict`: `\"PROCEED\"` or `\"HOLD\"`, `log`: `\"{eval_log_rel}\"`, `summary`: 1-sentence causal finding, `drift_origin`: exact slug/commit/passage if `HOLD` else `\"none\"`). Do NOT call `send_message`."
    )

    try:
        ev = await agent(
            prompt=prompt,
            schema=CONVERGENCE_EVAL_SCHEMA,
            role=f"Surprise Evaluator (before {next_label}): {primary_origin}",
            type_name=recap_type,
            workspace="inherit",
            model=agent_model,
        )
    except Exception as exc:
        if is_quota_exhaustion_error(str(exc)):
            return "QUOTA_EXHAUSTED", {
                **surprise_info,
                "verdict": "HOLD",
                "reason": "quota_exhausted",
                "input_log": input_log_rel,
                "log": eval_log_rel,
                "summary": f"Surprise evaluator hit HTTP 429 quota exhaustion before {next_label}.",
            }
        eval_path = root / eval_log_rel
        eval_path.parent.mkdir(parents=True, exist_ok=True)
        eval_path.write_text(
            f"# Convergence Surprise Hold (`{primary_origin}` before `{next_label}`)\n\n"
            f"- **Verdict:** `HOLD` (evaluator error: `{type(exc).__name__}: {exc}`)\n"
            f"- **Evidence File:** `{input_log_rel}`\n",
            encoding="utf-8",
        )
        return "HOLD", {
            **surprise_info,
            "verdict": "HOLD",
            "reason": f"evaluator_error: {type(exc).__name__}",
            "input_log": input_log_rel,
            "log": eval_log_rel,
            "summary": f"Surprise evaluator crashed before {next_label}: {type(exc).__name__}: {exc}",
        }

    post_dirty = await snapshot_dirty_paths(root=root)
    unexpected_dirty = sorted(post_dirty - pre_dirty)
    verdict = str(ev.get("verdict") or "HOLD").strip().upper()
    summary = str(ev.get("summary") or "").strip()
    drift_origin = str(ev.get("drift_origin") or "").strip()
    if unexpected_dirty:
        verdict = "HOLD"
        summary = f"Read-only surprise evaluator modified tracked file(s): {', '.join(unexpected_dirty)}. {summary}".strip()
    if verdict not in ("PROCEED", "HOLD"):
        verdict = "HOLD"

    return verdict, {
        **surprise_info,
        "verdict": verdict,
        "reason": "evaluated_proceed" if verdict == "PROCEED" else "evaluated_hold",
        "input_log": input_log_rel,
        "log": eval_log_rel,
        "summary": summary,
        "drift_origin": drift_origin,
        "unexpected_dirty": unexpected_dirty,
    }


def _is_noop_todo_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped or re.match(rf"^{SIGNOFF_META_PREFIX_PAT}", stripped):
        return True
    body = re.sub(r"^(?:[-*]\s+)?(?:\[\s*[xX]?\s*\]\s+)?", "", stripped).strip("*_`() \t")
    if not body:
        return True
    if re.match(
        r"^(?:none|n/?a|no\s+(?:new\s+|cross-node\s+|out-of-file\s+)?items?(?:\s+to\s+(?:add|report|record))?|nothing(?:\s+to\s+(?:add|report|record))?)(?:\s*[.:—–\-;(].*)?$",
        body,
        flags=re.IGNORECASE,
    ):
        return True
    if re.search(
        r"\b(?:already\s+(?:resolved|fixed|settled|covered|updated|addressed)|no\s+further\s+action|can\s+be\s+(?:closed|pruned|removed|cleared))\b",
        body,
        flags=re.IGNORECASE,
    ) and not re.search(
        r"\b(?:still|remaining|open\s+defect|unfinished|needs?\s+(?:fix|update|edit))\b",
        body,
        flags=re.IGNORECASE,
    ):
        return True
    return False


def parse_sleep_book_sync_from_wave(wave_text: str) -> list[dict]:
    """Return `[{slug, checked, hold}]` items under `## Sleep Book Sync` in `work/wave.md`."""
    _, sections = parse_wave_sections(wave_text)
    items: list[dict] = []
    for heading, body in sections:
        if not heading.startswith("## Sleep Book Sync"):
            continue
        for line in body:
            m = re.match(rf"^-\s+\[([ xX]|HOLD[^\]]*)\]\s+`({BOOK_SURFACE_PAT})`", line)
            if not m:
                continue
            status = m.group(1)
            items.append(
                {
                    "slug": m.group(2),
                    "checked": status.lower() == "x",
                    "hold": status.startswith("HOLD"),
                }
            )
    return items


def active_sleep_work_dirs(wave_text: str, *, root: Path = ROOT) -> list[str]:
    """Return sorted `work/<dir>` names belonging strictly to the active `/sleep` wave in `wave_text`."""
    work_root = root / "work"
    if not wave_text.strip() or not work_root.is_dir():
        return []
    names: set[str] = set()
    for sp in ("_plan-consolidation", "_reverse-link-sweep", "_post-wave-sweep"):
        if is_wave_item_checked(wave_text, sp):
            names.add(sp)
    if is_wave_item_checked(wave_text, "_post-wave-sweep"):
        for r in range(1, max_spost_round_in_wave(wave_text) + 1):
            names.add(f"_post-wave-sweep-r{r}")

    layers_for_slug: dict[str, list[str]] = {}
    for lyr in parse_sleep_layers_from_wave(wave_text):
        for it in lyr["items"]:
            if it["checked"]:
                layers_for_slug.setdefault(it["slug"], []).append(lyr["label"])
    for slug, labels in layers_for_slug.items():
        names.add(slug)
        for prev_lbl in labels[:-1]:
            names.add(f"_{_safe_layer_tag(prev_lbl)}-{slug}")

    result: list[str] = []
    for name in sorted(names):
        cand = work_root / name
        if cand.is_dir() and not cand.is_symlink():
            result.append(name)
    return result


def collect_sleep_book_todos(*, root: Path = ROOT) -> dict[str, list[str]]:
    """Scan active wave `work/*/notes.md` `### For work/todo.md` blocks for `_book:<name>` items."""
    work_root = root / "work"
    book_dir = root / "content" / "book"
    if not work_root.is_dir() or not book_dir.is_dir():
        return {}
    valid_books = {f"_book:{p.stem}" for p in book_dir.glob("*.md") if p.is_file()}
    wave_path = work_root / "wave.md"
    wave_text = wave_path.read_text(encoding="utf-8") if wave_path.is_file() else ""
    checked_books = {
        it["slug"] for it in parse_sleep_book_sync_from_wave(wave_text) if it["checked"] or it["hold"]
    }

    heading_re = re.compile(
        r"^#{2,4}\s+For\s+`?work/todo\.md`?\b[^\n]*$",
        flags=re.IGNORECASE | re.MULTILINE,
    )
    stop_re = re.compile(
        rf"\n(?:#{{1,6}}\s+|{SIGNOFF_META_PREFIX_PAT}|---+\s*$)",
        flags=re.MULTILINE,
    )
    book_ref_re = re.compile(rf"(?<![A-Za-z0-9_/-])`?({BOOK_SURFACE_PAT})`?(?![A-Za-z0-9_/@-])")

    grouped: dict[str, list[str]] = {}
    seen_per_book: dict[str, set[str]] = {}
    for name in active_sleep_work_dirs(wave_text, root=root):
        entry = work_root / name
        notes_path = entry / "notes.md"
        if not notes_path.is_file():
            continue
        text = notes_path.read_text(encoding="utf-8", errors="replace")
        for hm in heading_re.finditer(text):
            after = text[hm.end() :]
            sm = stop_re.search(after)
            chunk = after[: sm.start()] if sm else after
            for raw_line in chunk.splitlines():
                stripped = raw_line.strip()
                if not stripped or not stripped.startswith("- "):
                    continue
                if re.match(r"^-\s+\[[xX]\]\s+", stripped):
                    continue
                if _is_noop_todo_line(stripped):
                    continue
                matched_books = [b for b in book_ref_re.findall(stripped) if b in valid_books]
                for b in matched_books:
                    if b in checked_books:
                        continue
                    norm = re.sub(r"\s+", " ", stripped).strip()
                    if norm not in seen_per_book.setdefault(b, set()):
                        seen_per_book[b].add(norm)
                        grouped.setdefault(b, []).append(f"{stripped} (from `{name}/notes.md`)")

    def _sort_key(b: str) -> tuple[int, str]:
        if b == "_book:preface":
            return (0, b)
        if b == "_book:index-of-premises":
            return (2, b)
        return (1, b)

    return {b: grouped[b] for b in sorted(grouped.keys(), key=_sort_key)}


def archive_prior_workspace(slug: str, prev_tag: str, *, root: Path = ROOT) -> Path | None:
    src = root / "work" / slug
    safe_tag = _safe_layer_tag(prev_tag)
    dst = root / "work" / f"_{safe_tag}-{slug}"
    if not src.is_dir():
        return dst if dst.is_dir() else None
    if dst.exists():
        shutil.rmtree(src, ignore_errors=True)
        return dst
    shutil.move(str(src), str(dst))
    return dst


def resolve_prior_notes_paths(
    priors: list[str],
    prior_commit_layer: dict[tuple[str, str], str],
    cur_target_slugs: set[str],
    *,
    prior_layer_of_slug: dict[str, str] | None = None,
    root: Path = ROOT,
) -> list[str]:
    paths: list[str] = []
    for tok in priors:
        if "@" not in tok:
            continue
        p, sha = tok.split("@", 1)
        src_tag = prior_commit_layer.get((p, sha.lower()))
        if (
            src_tag
            and prior_layer_of_slug is not None
            and prior_layer_of_slug.get(p) == src_tag
            and p not in cur_target_slugs
        ):
            live_rel = f"work/{p}/notes.md"
            if (root / live_rel).is_file():
                if live_rel not in paths:
                    paths.append(live_rel)
                continue
        if src_tag:
            arch_rel = f"work/_{_safe_layer_tag(src_tag)}-{p}/notes.md"
            if (root / arch_rel).is_file():
                if arch_rel not in paths:
                    paths.append(arch_rel)
                continue
        if p not in cur_target_slugs:
            live_rel = f"work/{p}/notes.md"
            if (root / live_rel).is_file() and live_rel not in paths:
                paths.append(live_rel)
    return paths


async def resolve_sweep_prior_tokens(
    raw_priors: list | None,
    known_commits: dict[str, str],
    all_posts: set[str],
    fallback_tokens: list[str],
    *,
    allowed_slugs: set[str] | None = None,
    root: Path = ROOT,
) -> list[str]:
    resolved: list[str] = []
    for raw in raw_priors or []:
        tok = str(raw).strip().strip("`")
        if not tok:
            continue
        sha = ""
        if "@" in tok:
            slug, raw_sha = tok.split("@", 1)
            slug = slug.removesuffix(".md").removeprefix("content/posts/").strip()
            raw_sha = raw_sha.strip().lower()
            if re.fullmatch(r"[0-9a-f]{7,40}", raw_sha):
                sha = raw_sha
        else:
            slug = tok.removesuffix(".md").removeprefix("content/posts/").strip()
        if allowed_slugs is not None and slug not in allowed_slugs:
            continue
        if slug not in all_posts:
            continue
        if not sha:
            sha = known_commits.get(slug, "")
        if not sha:
            proc = await run_cmd(
                ["git", "log", "-1", "--format=%h", "--", f"content/posts/{slug}.md"],
                cwd=root,
                check=False,
            )
            sha = proc.stdout.strip().lower() if proc.returncode == 0 else ""
        if sha:
            cand = f"{slug}@{sha}"
            if cand not in resolved:
                resolved.append(cand)
    return resolved if resolved else list(fallback_tokens)


async def resolve_origins(raw_origins: object, *, root: Path = ROOT) -> list[tuple[str, str]]:
    tokens: list[str] = []
    if isinstance(raw_origins, list):
        tokens = [str(x).strip() for x in raw_origins if str(x).strip()]
    elif isinstance(raw_origins, str) and raw_origins.strip():
        tokens = [t.strip() for t in re.split(r"[\s,]+", raw_origins.strip()) if t.strip()]

    if tokens:
        resolved: list[tuple[str, str]] = []
        seen: set[str] = set()
        for tok in tokens:
            if "@" in tok:
                slug, sha = tok.split("@", 1)
                slug = slug.removesuffix(".md").removeprefix("content/posts/")
                sha = sha.strip().lower()
            else:
                slug = tok.removesuffix(".md").removeprefix("content/posts/")
                proc = await run_cmd(
                    ["git", "log", "-1", "--format=%h", "--", f"content/posts/{slug}.md"],
                    cwd=root,
                    check=True,
                )
                sha = proc.stdout.strip().lower()
            post_path = root / "content" / "posts" / f"{slug}.md"
            if not post_path.is_file():
                raise RuntimeError(f"Origin post does not exist: content/posts/{slug}.md")
            if not sha:
                raise RuntimeError(f"Could not resolve git commit sha for origin: {slug}")
            if slug not in seen:
                seen.add(slug)
                resolved.append((slug, sha))
        return resolved

    wave_path = root / "work" / "wave.md"
    if wave_path.is_file():
        wave_origins = parse_origins_from_wave(wave_path.read_text(encoding="utf-8"))
        if wave_origins:
            return wave_origins

    # Fallback: most recently added post in content/posts/
    proc = await run_cmd(
        ["git", "log", "-n", "20", "--diff-filter=A", "--name-only", "--format=%h", "--", "content/posts"],
        cwd=root,
        check=True,
    )
    cur_sha = ""
    for line in proc.stdout.splitlines():
        s = line.strip()
        if not s:
            continue
        if re.fullmatch(r"[0-9a-f]{7,40}", s):
            cur_sha = s
            continue
        if s.startswith("content/posts/") and s.endswith(".md") and not s.endswith("/README.md"):
            slug = Path(s).stem
            if (root / s).is_file() and cur_sha:
                return [(slug, cur_sha)]
    raise RuntimeError("Could not determine /sleep origin set N from args, work/wave.md, or git log")


# --- Prompts ---


def build_node0_prompt(
    origins: list[tuple[str, str]],
    *,
    today: str,
    repair_error: str | None = None,
) -> str:
    origin_str = format_origins(origins)
    origin_paths = ", ".join(f"`content/posts/{slug}.md`" for slug, _ in origins)
    repair_block = ""
    if repair_error:
        repair_block = (
            "\n**REPAIR PASS (previous Stage 1 verification failed — fix this exact defect and re-verify):**\n"
            f"```text\n{repair_error}\n```\n"
        )
    return (
        f"Stage 1 `/sleep` Node 0 (`_plan-consolidation`) evaluation in `{ROOT}`.\n"
        f"- Active Prior(s): `{origin_str}` ({origin_paths})\n"
        f"- Workspace: `work/_plan-consolidation/` (`work/_plan-consolidation/notes.md`, plus `work/_plan-consolidation/draft.md` ONLY if `DELTA`)\n"
        f"- Today's sign-off date: `{today}`\n"
        "- Read `/Users/jingliang/.gemini/config/plugins/ontological-clarity/skills/ontological-clarity/SKILL.md`, all active prior post(s) above, `docs/wave-refinement-plan.md`, `docs/adapters/antigravity.md`, `AGENTS.md`, `docs/charters/*.md`, and `~/.grok/skills/*/SKILL.md` as needed. NEVER read `work/wave.md`.\n"
        "- Test strictly whether any active prior `N_i`'s cut exposes an operational contradiction or procedural blind spot in the plans/charters/skills (`\"非必要不变更，防止无意识漂移\"`).\n"
        f"- Record `# Node 0 Evaluation (_plan-consolidation) — Prior: {origin_str}` at the top of `work/_plan-consolidation/notes.md`.\n"
        f"- If `NO_DELTA`: write a 1-paragraph causal proof in `work/_plan-consolidation/notes.md` showing why Δy(plans | N) = 0 (plus any claims `N` moved, by `path:line` locator), compute `sha256(docs/wave-refinement-plan.md)`, append `VERDICT: NO_DELTA | RESTATERS: none`, `SUMMARY: <1-line>`, and `DRAFTER: confirmed_no_delta (file: docs/wave-refinement-plan.md, sha256: <64-hex>, date: {today})`, and verify via `python3 scripts/check-signoffs.py --stage1 _plan-consolidation`.\n"
        f"- If `DELTA`: write exact proposed edits in `work/_plan-consolidation/draft.md` (do NOT mutate tracked files directly), record moved claims and rationale in `work/_plan-consolidation/notes.md`, append `VERDICT: DELTA (terminal) | RESTATERS: none`, `SUMMARY: <1-line>`, and `DRAFTER: confirmed (file: work/_plan-consolidation/draft.md, sha256: <64-hex>, date: {today})`, and verify via `python3 scripts/check-signoffs.py --stage1 _plan-consolidation`.\n"
        f"{repair_block}"
        "**Mandatory completion rule:** Call `finish` matching the schema (`status`: `\"PASS\"` or `\"HOLD\"`, `verdict`: `\"DELTA\"`, `\"NO_DELTA\"`, or `\"HOLD\"`, `sha256`: exact 64-hex hash you signed, `log`: `\"work/_plan-consolidation/notes.md\"`). Do NOT call `send_message`."
    )


def build_reverse_sweep_prompt(
    origins: list[tuple[str, str]],
    *,
    today: str,
    repair_error: str | None = None,
) -> str:
    origin_str = format_origins(origins)
    origin_paths = ", ".join(f"`content/posts/{slug}.md`" for slug, _ in origins)
    repair_block = ""
    if repair_error:
        repair_block = (
            "\n**REPAIR PASS (previous Stage 1 verification failed — fix this exact defect and re-verify):**\n"
            f"```text\n{repair_error}\n```\n"
        )
    return (
        f"Stage 1 `/sleep` Pre-Wave Reverse-Link Sweep (`_reverse-link-sweep`) in `{ROOT}`.\n"
        f"- Active Prior(s): `{origin_str}` ({origin_paths}) and `work/_plan-consolidation/notes.md`\n"
        "- Deterministic Catalog: `work/_reverse-link-sweep/catalog.md` (all corpus posts outside `{N_1..N_k} ∪ links_out(N_i)`)\n"
        f"- Workspace: `work/_reverse-link-sweep/` (`work/_reverse-link-sweep/notes.md`)\n"
        f"- Today's sign-off date: `{today}`\n"
        "- Read `/Users/jingliang/.gemini/config/plugins/ontological-clarity/skills/ontological-clarity/SKILL.md`, all active prior post(s), `work/_plan-consolidation/notes.md`, `content/book/index-of-premises.md`, `content/book/*.md`, and `work/_reverse-link-sweep/catalog.md`. NEVER read `work/wave.md`.\n"
        "- Search full text (`content/posts/<slug>.md`, prose and diagram labels) for each claim moved by `{N_1..N_k}` using both EN and ZH terms; read full text of every shortlisted candidate before proposing it. Propose candidates `S_pre` ONLY where an unlinked post has an obvious contradiction or logical inconsistency against `{N_1..N_k}` (requiring `P -> N_i` or `N_i -> P`).\n"
        f"- Record `# Pre-Wave Reverse-Link Sweep — Prior: {origin_str}` in `work/_reverse-link-sweep/notes.md`, citing each moved claim strictly by `path:line` locator in the prior's file (never retyped quotes), the EN+ZH search terms, and full-text hits.\n"
        f"- Sign off against the real immutable input catalog `work/_reverse-link-sweep/catalog.md`: compute `sha256(work/_reverse-link-sweep/catalog.md)` and append:\n"
        f"  - If `S_pre` is empty: `VERDICT: NO_DELTA | RESTATERS: none`, `SUMMARY: <1-line>`, and `DRAFTER: confirmed_no_delta (file: work/_reverse-link-sweep/catalog.md, sha256: <64-hex>, date: {today})`.\n"
        f"  - If `S_pre` is non-empty: list each confirmed candidate with its triggering origin(s) `N_i@sha_i`, append `VERDICT: DELTA (terminal) | RESTATERS: none`, `SUMMARY: <1-line>`, and `DRAFTER: confirmed (file: work/_reverse-link-sweep/catalog.md, sha256: <64-hex>, date: {today})`.\n"
        "- Verify Stage 1 exit via `python3 scripts/check-signoffs.py --stage1 _reverse-link-sweep` before calling `finish`.\n"
        f"{repair_block}"
        "**Mandatory completion rule:** Call `finish` matching the schema (`status`: `\"PASS\"` or `\"HOLD\"`, `verdict`: `\"DELTA\"` if `S_pre` non-empty else `\"NO_DELTA\"`, `sha256`: exact 64-hex hash of `work/_reverse-link-sweep/catalog.md`, `candidates`: array of `{slug, priors, reason}` for `S_pre` where `reason` gives target/prior locators, `log`: `\"work/_reverse-link-sweep/notes.md\"`). Do NOT call `send_message`."
    )


def build_post_sweep_prompt(
    origins: list[tuple[str, str]],
    sweep_deltas: list[str],
    latest_commit_of_slug: dict[str, str],
    *,
    round_num: int,
    incremental: bool = False,
    today: str,
    repair_error: str | None = None,
) -> str:
    origin_str = format_origins(origins)
    deltas_str = (
        ", ".join(
            f"`{s}@{latest_commit_of_slug[s]}`" if s in latest_commit_of_slug else f"`{s}`"
            for s in sweep_deltas
        )
        if sweep_deltas
        else "none"
    )
    repair_block = ""
    if repair_error:
        repair_block = (
            "\n**REPAIR PASS (previous Stage 1 verification failed — fix this exact defect and re-verify):**\n"
            f"```text\n{repair_error}\n```\n"
        )
    if incremental:
        priors_line = (
            f"- Active Priors (Incremental Round {round_num} — newly shipped `DELTA` posts since round {round_num - 1}): "
            f"{deltas_str} (wave origin context: `{origin_str}`)\n"
        )
        iface_desc = "unvisited inbound interfaces into the newly shipped `DELTA` posts above"
        moved_desc = f"incremental git diff of only the newly shipped `DELTA` edits since round {round_num - 1}"
        scope_line = (
            f"- Scope: Focus strictly on claims moved by the newly shipped `DELTA` posts in `moved.md` above "
            f"(earlier rounds' moved claims were already swept; residual corpus tail belongs to `/deep-sleep`).\n"
        )
    else:
        priors_line = f"- Active Priors: origins `{origin_str}` and wave `DELTA` posts: {deltas_str}\n"
        iface_desc = "unvisited inbound interfaces into origins and wave `DELTA` posts"
        moved_desc = "git diff of shipped wave `DELTA` and any mid-wave origin edits"
        scope_line = ""
    return (
        f"Stage 1 `/sleep` Post-Wave Cross-Link Sweep (`_post-wave-sweep`, round {round_num}) in `{ROOT}`.\n"
        f"{priors_line}"
        "- Deterministic Inputs:\n"
        "  - `work/_post-wave-sweep/catalog.md` (unvisited posts outside `visited_sleep`)\n"
        f"  - `work/_post-wave-sweep/interfaces.md` ({iface_desc})\n"
        f"  - `work/_post-wave-sweep/moved.md` ({moved_desc})\n"
        f"- Workspace: `work/_post-wave-sweep/` (`work/_post-wave-sweep/notes.md`)\n"
        f"- Today's sign-off date: `{today}`\n"
        f"{scope_line}"
        "- Read `/Users/jingliang/.gemini/config/plugins/ontological-clarity/skills/ontological-clarity/SKILL.md`, the active prior post(s), `content/book/index-of-premises.md`, `content/book/*.md`, and all three deterministic input files above. NEVER read `work/wave.md`.\n"
        "- Verify that no newly refined `DELTA` cut missed a causally required cross-link or left an unvisited post contradicting/restating a claim moved during this sweep scope (read full text `content/posts/<slug>.md` of any candidate before proposing it; cite moved claims strictly by `path:line` locator).\n"
        f"- Record `# Post-Wave Cross-Link Sweep (round {round_num}) — Prior: {origin_str}` in `work/_post-wave-sweep/notes.md`.\n"
        f"- Sign off against `work/_post-wave-sweep/catalog.md`: compute `sha256(work/_post-wave-sweep/catalog.md)` and append:\n"
        f"  - If `S_post` is empty: `VERDICT: NO_DELTA | RESTATERS: none`, `SUMMARY: <1-line>`, and `DRAFTER: confirmed_no_delta (file: work/_post-wave-sweep/catalog.md, sha256: <64-hex>, date: {today})`.\n"
        f"  - If `S_post` is non-empty: list each confirmed candidate with its triggering prior(s) in `slug@sha` format, append `VERDICT: DELTA (terminal) | RESTATERS: none`, `SUMMARY: <1-line>`, and `DRAFTER: confirmed (file: work/_post-wave-sweep/catalog.md, sha256: <64-hex>, date: {today})`.\n"
        "- Verify Stage 1 exit via `python3 scripts/check-signoffs.py --stage1 _post-wave-sweep` before calling `finish`.\n"
        f"{repair_block}"
        "**Mandatory completion rule:** Call `finish` matching the schema (`status`: `\"PASS\"` or `\"HOLD\"`, `verdict`: `\"DELTA\"` if `S_post` non-empty else `\"NO_DELTA\"`, `sha256`: exact 64-hex hash of `work/_post-wave-sweep/catalog.md`, `candidates`: array of `{slug, priors, reason}` where `priors` uses `slug@sha` tokens from Active Priors and `reason` gives target/prior locators, `log`: `\"work/_post-wave-sweep/notes.md\"`). Do NOT call `send_message`."
    )


def build_sleep_drafter_prompt(
    node: dict,
    *,
    layer_label: str,
    today: str,
    origins: list[tuple[str, str]] | None = None,
    repair_error: str | None = None,
    reopen_t_items: bool = False,
) -> str:
    slug = node["slug"]
    priors: list[str] = node["priors"]
    prior_str = ", ".join(priors)
    prior_files = ", ".join(f"`content/posts/{p.split('@', 1)[0]}.md`" for p in priors)
    is_l1 = layer_label == "L1"
    prior_notes = node.get("prior_notes") or []
    sweep_reason = str(node.get("sweep_reason") or "").strip()
    sweep_reason_line = f"- Sweep trigger locator/reason: {sweep_reason}\n" if sweep_reason else ""
    notes_hint = (
        f" (read {', '.join(f'`{p}`' for p in prior_notes)} alongside the prior post)"
        if prior_notes
        else ""
    )
    origin_anchor_line = ""
    if not is_l1 and origins:
        origin_str = format_origins(origins)
        origin_paths = ", ".join(f"`content/posts/{o_slug}.md`" for o_slug, _ in origins)
        origin_anchor_line = (
            f"- Wave Origin Anchor (`N`): `{origin_str}` ({origin_paths}) — read alongside active prior(s) so any `{layer_label}` refinement stays bounded to `N` and `/ontological-clarity` "
            "(test the actual causal mechanism in context, never hardening a previous hop's shorthand into a standing verbal/stylistic rule; if aligning to `Prior` would overextend beyond `N` or collide with `/ontological-clarity`, do not propagate it—return `NO_DELTA` where the target holds under `/ontological-clarity` and `N`, or `HOLD` on a genuine premise conflict).\n"
        )
    carry_over_ref = (
        "`work/carry-over.md`, "
        if is_l1 and (ROOT / "work" / "carry-over.md").is_file()
        else ""
    )
    layer_rule = (
        "In `L1`, test strictly whether the target has an obvious contradiction or logical inconsistency against `N`'s cut, OR requires the direct reverse link `[<N>](../<N>/)` at a step its derivation already takes (which is `DELTA (terminal)` when no claim is contradicted), OR has a broken repository / 1:1 EN-ZH `信` invariant."
        if is_l1
        else f"In `{layer_label}`, test strictly whether the target has an obvious contradiction or logical inconsistency with the claim moved by active prior(s) `{prior_str}`{notes_hint}, anchored to Wave Origin `N` and `/ontological-clarity`."
    )
    repair_block = ""
    if repair_error:
        repair_block = (
            "\n**REPAIR PASS (previous Stage 1 verification failed — fix this exact defect and re-verify):**\n"
            f"```text\n{repair_error}\n```\n"
        )
    elif reopen_t_items:
        repair_block = (
            f"\n**REOPENED STAGE 1 (Translator logged T-item(s) in `work/{slug}/notes.md`):**\n"
            f"Read `work/{slug}/notes.md`, resolve every logged T-item cleanly in `work/{slug}/en.md`, "
            f"re-verify (`python3 scripts/audit-post.py work/{slug}/en.md` and `python3 scripts/check-signoffs.py --stage1 {slug}`), "
            "and update `DRAFTER: confirmed` with the new 64-hex `sha256`.\n"
        )

    return (
        f"Stage 1 `/sleep` `{layer_label}` prior-conditioned evaluation for `{slug}` in `{ROOT}`.\n"
        f"- Active Prior(s): `{prior_str}` ({prior_files})\n"
        f"{origin_anchor_line}"
        f"{sweep_reason_line}"
        f"- Target file: `content/posts/{slug}.md`\n"
        f"- Workspace: `work/{slug}/` (`work/{slug}/notes.md`, plus `work/{slug}/en.md` if `DELTA`)\n"
        f"- Today's sign-off date: `{today}`\n"
        f"- Mode: `/sleep` (`{layer_label}`) under `/ontological-clarity` and `\"非必要不变更，防止无意识漂移\"`. {layer_rule}\n"
        f"- Read `/Users/jingliang/.gemini/config/plugins/ontological-clarity/skills/ontological-clarity/SKILL.md`, `AGENTS.md`, `content/posts/README.md`, {carry_over_ref}the active prior post(s), `content/posts/<slug>.md`, linked neighbors as needed, and relevant entries in `content/book/index-of-premises.md`. NEVER read `work/wave.md`.\n"
        f"- Put `# {layer_label} Evaluation ({slug}) — Prior: {prior_str}` on line 1 of `work/{slug}/notes.md`.\n"
        "- Never open `DELTA` for minor improvements, optional polish, thematic link-stuffing, or external \"ground truth\" rechecking.\n"
        "- **Book / Index updates (`### For work/todo.md`, never inline staged prose):** Never stage inline `content/book/index-of-premises.md` replacements in `work/<slug>/notes.md` during `/sleep`. If your moved cut contradicts any entry in `content/book/index-of-premises.md` or another `content/book/<name>.md` surface, record a **self-contained** 1-line `_book:<name>` item under `### For work/todo.md` naming the exact `### ` heading, line numbers, contradicted wording, and moved cut (never pointing to ephemeral `work/<slug>/notes.md`); `/sleep`'s conditional final `Sleep Book Sync` pass settles flagged `_book:<name>` surfaces directly after `_post-wave-sweep`.\n"
        f"- If `NO_DELTA`: write a 1-paragraph causal proof relative to `{prior_str}` in `work/{slug}/notes.md` (plus any self-contained 1-line `### For work/todo.md` note if an out-of-file `_book:<name>`/cross-node issue applies), append `VERDICT: NO_DELTA | RESTATERS: none`, `SUMMARY: <1-line>`, and `DRAFTER: confirmed_no_delta (file: content/posts/{slug}.md, sha256: <64-hex>, date: {today})`, and run `python3 scripts/check-signoffs.py --stage1 {slug}`.\n"
        f"- If `DELTA`: run `python3 scripts/interleave-post.py --split {slug}`, edit pure English Markdown in `work/{slug}/en.md`, inspect `node scripts/project-posts-graph.mjs --interfaces {slug}`, document whether the core cut moved and any restating `links_in({slug})` members (plus a full-text search across `content/posts/` for any `(new_claim)` moved beyond the active prior) in `work/{slug}/notes.md`, run `python3 scripts/audit-post.py work/{slug}/en.md`, append `VERDICT: DELTA (terminal|propagates|propagates: core) | RESTATERS: ...` (`DELTA (propagates: core)` when the core cut moved; `DELTA (propagates)` with explicit `RESTATERS: <slug:line>[ (new_claim)], ...` when the core cut is unchanged and secondary restaters exist; `DELTA (terminal) | RESTATERS: none` otherwise), `SUMMARY: <1-line>`, and `DRAFTER: confirmed (file: work/{slug}/en.md, sha256: <64-hex>, date: {today})`, and verify via `python3 scripts/check-signoffs.py --stage1 {slug}`.\n"
        f"{repair_block}"
        f"**Mandatory completion rule:** Call `finish` matching the schema (`status`: `\"PASS\"` or `\"HOLD\"`, `verdict`: `\"DELTA\"`, `\"NO_DELTA\"`, or `\"HOLD\"`, `sha256`: exact 64-hex hash you signed in `notes.md`, `log`: `\"work/{slug}/notes.md\"`). Do NOT call `send_message`."
    )


def build_sleep_book_drafter_prompt(
    book_slug: str,
    todo_items: list[str],
    origins: list[tuple[str, str]],
    *,
    today: str,
    repair_error: str | None = None,
    reopen_t_items: bool = False,
) -> str:
    target_rel = f"content/book/{book_slug[6:]}.md"
    origin_str = format_origins(origins)
    items_block = "\n".join(f"  {item}" for item in todo_items) if todo_items else "  (inspect active wave DELTA posts linked in this book surface)"
    repair_block = ""
    if repair_error:
        repair_block = (
            "\n**REPAIR PASS (previous Stage 1 verification failed — fix this exact defect and re-verify):**\n"
            f"```text\n{repair_error}\n```\n"
        )
    elif reopen_t_items:
        repair_block = (
            f"\n**REOPENED STAGE 1 (Translator logged T-item(s) in `work/{book_slug}/notes.md`):**\n"
            f"Read `work/{book_slug}/notes.md`, resolve every logged T-item cleanly in `work/{book_slug}/en.md`, "
            f"re-verify `AGENTS.md` book invariants manually (do NOT run `audit-post.py`) and `python3 scripts/check-signoffs.py --stage1 {book_slug}`, "
            "and update `DRAFTER: confirmed` with the new 64-hex `sha256`.\n"
        )
    return (
        f"Stage 1 `/sleep` conditional `Sleep Book Sync` evaluation for `{book_slug}` in `{ROOT}`.\n"
        f"- Active Wave Origin(s): `{origin_str}`\n"
        f"- Target book surface: `{target_rel}`\n"
        f"- Workspace: `work/{book_slug}/` (`work/{book_slug}/notes.md`, plus `work/{book_slug}/en.md` if `DELTA`)\n"
        f"- Today's sign-off date: `{today}`\n"
        "- Flagged wave item(s) to evaluate and align strictly against the committed `content/posts/*.md` edge (do NOT audit unrelated entries):\n"
        f"{items_block}\n"
        f"- Read `/Users/jingliang/.gemini/config/plugins/ontological-clarity/skills/ontological-clarity/SKILL.md`, `AGENTS.md` (§6 Book prose invariants), `{target_rel}`, and each cited source post in `content/posts/`. NEVER read `work/wave.md`.\n"
        f"- Open `DELTA` strictly where `{target_rel}` contradicts a cut moved by this wave (or has a broken `AGENTS.md` §6 invariant in a flagged entry). Leave all unflagged entries untouched.\n"
        f"- If `NO_DELTA`: write your concise causal trace in `work/{book_slug}/notes.md`, append `VERDICT: NO_DELTA | RESTATERS: none`, `SUMMARY: <1-line>`, and `DRAFTER: confirmed_no_delta (file: {target_rel}, sha256: <64-hex>, date: {today})`, and run `python3 scripts/check-signoffs.py --stage1 {book_slug}`.\n"
        f"- If `DELTA`: run `python3 scripts/interleave-post.py --split {book_slug}`, update strictly the flagged English sentences in `work/{book_slug}/en.md`, verify `AGENTS.md` §6 book prose invariants manually (do NOT run `audit-post.py` on `_book:` surfaces), write a concise Stage 1 → Stage 2 structural & ZH-only handoff checklist in `work/{book_slug}/notes.md` listing every edited heading/entry, append `VERDICT: DELTA (terminal) | RESTATERS: none`, `SUMMARY: <1-line>`, and `DRAFTER: confirmed (file: work/{book_slug}/en.md, sha256: <64-hex>, date: {today})`, and verify via `python3 scripts/check-signoffs.py --stage1 {book_slug}`.\n"
        f"{repair_block}"
        f"**Mandatory completion rule:** Call `finish` matching the schema (`status`: `\"PASS\"` or `\"HOLD\"`, `verdict`: `\"DELTA\"`, `\"NO_DELTA\"`, or `\"HOLD\"`, `sha256`: exact 64-hex hash you signed in `notes.md`, `log`: `\"work/{book_slug}/notes.md\"`). Do NOT call `send_message`."
    )


def build_translator_prompt(
    slug: str,
    *,
    en_sha: str,
    today: str,
    repair_error: str | None = None,
) -> str:
    is_book = slug.startswith("_book:")
    check_line = (
        f"- Otherwise run `python3 scripts/interleave-post.py --check {slug}` (do NOT run `audit-post.py` on `_book:` surfaces; verify `AGENTS.md` §6 book prose invariants manually), then append `TRANSLATOR: confirmed (file: work/{slug}/zh.md, sha256: <64-hex>, source_sha256: {en_sha}, date: {today})` to `work/{slug}/notes.md`.\n"
        if is_book
        else f"- Otherwise run `python3 scripts/interleave-post.py --check {slug}` and `python3 scripts/audit-post.py work/{slug}/zh.md`, then append `TRANSLATOR: confirmed (file: work/{slug}/zh.md, sha256: <64-hex>, source_sha256: {en_sha}, date: {today})` to `work/{slug}/notes.md`.\n"
    )
    scope_line = (
        f"- Read `AGENTS.md` and the Stage 1 → Stage 2 handoff checklist in `work/{slug}/notes.md`. Sync strictly the edited entries in `work/{slug}/zh.md` against locked `work/{slug}/en.md` with 1:1 `信` fidelity and native Chinese `达/雅` cadence, leaving all untouched entries intact.\n"
        if is_book
        else f"- Read `AGENTS.md` and the linked posts/Index entries in context. Audit the entire `work/{slug}/zh.md` line-by-line against `work/{slug}/en.md` for 1:1 `信` fidelity, native Chinese `达/雅` cadence, and pure-Chinese headers/anchors/diagrams.\n"
    )
    repair_block = ""
    if repair_error:
        repair_block = (
            "\n**REPAIR PASS (previous Stage 2 verification failed — fix this exact error and re-verify):**\n"
            f"```text\n{repair_error}\n```\n"
        )
    return (
        f"Stage 2 translation and 1:1 `信 / 达 / 雅` verification for `{slug}` in `{ROOT}`.\n"
        f"- Locked source: `work/{slug}/en.md` (expected `sha256`: `{en_sha}`)\n"
        f"- Baseline Chinese file: `work/{slug}/zh.md` (produced by `--split`)\n"
        f"- Notes / handoff file: `work/{slug}/notes.md`\n"
        f"- Today's sign-off date: `{today}`\n"
        "- Follow `docs/charters/translator.md`: recompute `sha256(work/<slug>/en.md)`, verify it matches `DRAFTER: confirmed`, and write `HANDOFF_CONFIRMED: work/<slug>/en.md (sha256: <hash>)` on its own line in `work/{slug}/notes.md`.\n"
        f"{scope_line}"
        "- If `en.md` has a source flaw or ambiguity, log T-items (`T1..Tn`) in `work/{slug}/notes.md` and call `finish` with `status=\"REOPEN_STAGE1\"`.\n"
        f"{check_line}"
        f"{repair_block}"
        f"**Mandatory completion rule:** Call `finish` matching the schema (`status`: `\"PASS\"`, `\"REOPEN_STAGE1\"`, `\"FAIL\"`, or `\"HOLD\"`, `sha256`: exact 64-hex hash of `work/{slug}/zh.md` if `PASS`, `t_items`: integer count if `REOPEN_STAGE1`, `log`: `\"work/{slug}/notes.md\"`). Do NOT call `send_message`."
    )


# --- Verification gates ---


def parse_verdict_from_signoff_stdout(stdout: str) -> str | None:
    m = re.search(r"\(verdict=(.+?)\)\s*$", stdout, flags=re.MULTILINE)
    return m.group(1).strip() if m else None


async def verify_stage1_sweep(
    slug: str,
    expected_sha: str,
    *,
    root: Path = ROOT,
) -> tuple[bool, str | None, str | None, str]:
    proc = await run_cmd(["python3", "scripts/check-signoffs.py", "--stage1", slug], cwd=root)
    if proc.returncode != 0:
        return False, None, None, f"check-signoffs --stage1 {slug} failed:\n{tail_output(proc)}"
    verdict = parse_verdict_from_signoff_stdout(proc.stdout)
    if not verdict:
        return False, None, None, f"Could not parse verdict from --stage1 output: {proc.stdout!r}"

    if slug == "_plan-consolidation":
        artifact = (
            root / "docs" / "wave-refinement-plan.md"
            if verdict == "NO_DELTA"
            else root / "work" / slug / "draft.md"
        )
    else:
        artifact = root / "work" / slug / "catalog.md"
    if not artifact.is_file():
        return False, None, None, f"Missing expected sweep artifact {artifact.relative_to(root).as_posix()}"
    disk_sha = sha256_file(artifact)
    if expected_sha and expected_sha != disk_sha:
        return (
            False,
            None,
            None,
            f"Sweep {slug} sha256 mismatch: finish reported {expected_sha}, disk {artifact.name} is {disk_sha}",
        )
    return True, verdict, disk_sha, ""


async def verify_stage1_node(
    slug: str,
    expected_sha: str,
    *,
    root: Path = ROOT,
) -> tuple[bool, str | None, str | None, str]:
    is_book = slug.startswith("_book:")
    proc = await run_cmd(["python3", "scripts/check-signoffs.py", "--stage1", slug], cwd=root)
    if proc.returncode != 0:
        return False, None, None, f"check-signoffs --stage1 failed:\n{tail_output(proc)}"
    verdict = parse_verdict_from_signoff_stdout(proc.stdout)
    if not verdict:
        return False, None, None, f"Could not parse verdict from --stage1 output: {proc.stdout!r}"
    if verdict == "NO_DELTA":
        target_path = (
            root / "content" / "book" / f"{slug[6:]}.md"
            if is_book
            else root / "content" / "posts" / f"{slug}.md"
        )
        disk_sha = sha256_file(target_path)
        return True, "NO_DELTA", disk_sha, ""
    en_path = root / "work" / slug / "en.md"
    if not en_path.is_file():
        return False, None, None, f"Missing work/{slug}/en.md after Stage 1 DELTA sign-off"
    en_sha = sha256_file(en_path)
    if expected_sha != en_sha:
        return False, None, None, f"Stage 1 DELTA sha256 mismatch: finish reported {expected_sha}, disk en.md is {en_sha}"
    if not is_book:
        audit = await run_cmd(["python3", "scripts/audit-post.py", f"work/{slug}/en.md"], cwd=root)
        if audit.returncode != 0:
            return False, None, None, f"audit-post.py work/{slug}/en.md failed:\n{tail_output(audit)}"
    return True, verdict, en_sha, ""


async def verify_stage2_node(
    slug: str,
    expected_zh_sha: str,
    *,
    root: Path = ROOT,
) -> tuple[bool, str | None, str | None, str]:
    is_book = slug.startswith("_book:")
    chk = await run_cmd(["python3", "scripts/interleave-post.py", "--check", slug], cwd=root)
    if chk.returncode != 0:
        return False, None, None, f"interleave-post --check failed:\n{tail_output(chk)}"
    if not is_book:
        audit = await run_cmd(["python3", "scripts/audit-post.py", f"work/{slug}/zh.md"], cwd=root)
        if audit.returncode != 0:
            return False, None, None, f"audit-post.py work/{slug}/zh.md failed:\n{tail_output(audit)}"
    zh_path = root / "work" / slug / "zh.md"
    if not zh_path.is_file():
        return False, None, None, f"Missing work/{slug}/zh.md after Stage 2"
    zh_sha = sha256_file(zh_path)
    if expected_zh_sha != zh_sha:
        return False, None, None, f"Stage 2 zh.md sha256 mismatch: finish reported {expected_zh_sha}, disk zh.md is {zh_sha}"
    signoff = await run_cmd(["python3", "scripts/check-signoffs.py", slug], cwd=root)
    if signoff.returncode != 0:
        return False, None, None, f"check-signoffs {slug} failed:\n{tail_output(signoff)}"
    verdict = parse_verdict_from_signoff_stdout(signoff.stdout)
    if not verdict:
        return False, None, None, f"Could not parse verdict from check-signoffs output: {signoff.stdout!r}"
    return True, verdict, zh_sha, ""


async def is_pages_deploy_only_failure(run_id: str, *, root: Path = ROOT) -> bool:
    """Return True iff GitHub Actions `run_id` passed `build` and failed only in `deploy`."""
    if not run_id:
        return False
    proc = await run_cmd(
        ["gh", "run", "view", run_id, "--json", "jobs"],
        cwd=root,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return False
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return False
    jobs = {
        str(j.get("name", "")): (str(j.get("status", "")), str(j.get("conclusion", "")))
        for j in data.get("jobs", [])
        if isinstance(j, dict)
    }
    return jobs.get("build") == ("completed", "success") and jobs.get("deploy") in (
        ("completed", "failure"),
        ("completed", "timed_out"),
        ("completed", "cancelled"),
    )


async def watch_and_verify_deploy(
    commit_sha: str,
    delta_slugs: list[str],
    *,
    label: str,
    root: Path = ROOT,
) -> tuple[str, list[str]]:
    """Watch GitHub Pages deploy, applying at most 1 fresh-SHA retry strictly on build=success, deploy=failure."""
    problems: list[str] = []
    watch = await run_cmd(["bash", "scripts/watch-deploy.sh"], cwd=root, check=False)
    rm = re.search(r"Watching GitHub Actions run (\d+)", watch.stdout)
    first_run_id = rm.group(1) if rm else ""

    if watch.returncode != 0 and first_run_id and await is_pages_deploy_only_failure(first_run_id, root=root):
        staged_now = await list_staged_paths(root=root)
        if not staged_now:
            if "log" in globals() and callable(globals()["log"]):
                log(
                    f"{label}: GitHub Pages deploy-only failure on run {first_run_id} "
                    f"(build=success); executing bounded 1-shot fresh-SHA retry"
                )
            retry_commit = await run_cmd(
                ["git", "commit", "--allow-empty", "-m", "chore(deploy): retry pages deploy"],
                cwd=root,
                check=False,
            )
            if retry_commit.returncode == 0:
                try:
                    await push_with_bounded_rebase(
                        root=root,
                        reverify_site=False,
                        label=f"{label} deploy retry",
                    )
                    retry_push_ok = True
                    retry_push_err = ""
                except RuntimeError as exc:
                    retry_push_ok = False
                    retry_push_err = str(exc)
                if retry_push_ok:
                    retry_dispatch = await run_cmd(
                        ["gh", "workflow", "run", "deploy.yml", "--ref", "main"],
                        cwd=root,
                        check=False,
                    )
                    if retry_dispatch.returncode == 0:
                        watch_retry = await run_cmd(["bash", "scripts/watch-deploy.sh", "--expect-run"], cwd=root, check=False)
                        rm_retry = re.search(r"Watching GitHub Actions run (\d+)", watch_retry.stdout)
                        retry_run_id = rm_retry.group(1) if rm_retry else ""
                        if watch_retry.returncode == 0:
                            deploy_run_id = (
                                f"{retry_run_id} (retry after {first_run_id})"
                                if retry_run_id
                                else f"verified (retry after {first_run_id})"
                            )
                            bad_urls = await verify_live_urls(delta_slugs)
                            if bad_urls:
                                problems.append(f"{label}: Live HTTP != 200 after deploy retry: {', '.join(bad_urls)}")
                            return deploy_run_id, problems
                        fail_tag = (
                            f"failed ({retry_run_id} after retry of {first_run_id})"
                            if retry_run_id
                            else f"failed (after retry of {first_run_id})"
                        )
                        problems.append(
                            f"{label}: watch-deploy.sh failed after 1-shot Pages retry of {commit_sha} "
                            f"(prior run {first_run_id}; {summarize_gate_error(tail_output(watch_retry))})"
                        )
                        return fail_tag, problems
                    problems.append(
                        f"{label}: watch-deploy.sh failed after push {commit_sha} (run {first_run_id}); "
                        f"1-shot workflow_dispatch failed ({summarize_gate_error(tail_output(retry_dispatch))})"
                    )
                    return f"failed ({first_run_id})", problems
                problems.append(
                    f"{label}: watch-deploy.sh failed after push {commit_sha} (run {first_run_id}); "
                    f"1-shot retry push failed ({summarize_gate_error(retry_push_err)})"
                )
                return f"failed ({first_run_id})", problems
            problems.append(
                f"{label}: watch-deploy.sh failed after push {commit_sha} (run {first_run_id}); "
                f"1-shot empty commit failed ({summarize_gate_error(tail_output(retry_commit))})"
            )
            return f"failed ({first_run_id})", problems

    if watch.returncode != 0:
        deploy_run_id = f"failed ({first_run_id})" if first_run_id else "failed"
        problems.append(
            f"{label}: watch-deploy.sh failed after push {commit_sha} "
            f"({summarize_gate_error(tail_output(watch))})"
        )
        return deploy_run_id, problems

    deploy_run_id = first_run_id or "verified"
    bad_urls = await verify_live_urls(delta_slugs)
    if bad_urls:
        problems.append(f"{label}: Live HTTP != 200 after deploy: {', '.join(bad_urls)}")
    return deploy_run_id, problems


async def verify_live_urls(delta_slugs: list[str]) -> list[str]:
    bad: list[str] = []
    for slug in delta_slugs:
        if slug == "_book:preface":
            url = f"{SITE_BASE}/"
        elif slug.startswith("_book:"):
            url = f"{SITE_BASE}/book/{slug[6:]}/"
        else:
            url = f"{SITE_BASE}/posts/{slug}/"
        code = "000"
        for attempt in range(8):
            proc = await run_cmd(["curl", "-sS", "-L", "-o", "/dev/null", "-w", "%{http_code}", url])
            code = proc.stdout.strip()
            if code == "200":
                break
            if attempt < 7:
                await asyncio.sleep(5)
        if code != "200":
            bad.append(f"{url} -> HTTP {code}")
    return bad


# --- Node & sweep execution ---


async def run_sleep_node(
    node: dict,
    sem: asyncio.Semaphore,
    *,
    layer_label: str,
    origins: list[tuple[str, str]],
    drafter_type: str,
    translator_type: str,
    agent_model: str,
) -> dict:
    slug = node["slug"]
    today = datetime.now().strftime("%Y-%m-%d")

    async with sem:
        if (ROOT / "work" / "_wake" / "interrupt").exists():
            return {"slug": slug, "state": "SKIPPED_FOR_WAKE"}

        stale_layer_arch = ROOT / "work" / f"_{_safe_layer_tag(layer_label)}-{slug}"
        if stale_layer_arch.is_dir() and not stale_layer_arch.is_symlink():
            shutil.rmtree(stale_layer_arch, ignore_errors=True)
        shutil.rmtree(ROOT / "work" / slug, ignore_errors=True)
        (ROOT / "work" / slug).mkdir(parents=True, exist_ok=True)

        repairs = 0
        repair_notes: list[str] = []

        # Stage 1: Drafter (+ at most 1 repair pass)
        dres = await agent(
            prompt=build_sleep_drafter_prompt(node, layer_label=layer_label, today=today, origins=origins),
            schema=DRAFTER_SCHEMA,
            role=f"Drafter ({layer_label}): {slug}",
            type_name=drafter_type,
            workspace="inherit",
            model=agent_model,
        )
        if dres["status"] == "FAIL":
            return {"slug": slug, "state": "FAIL", "error": dres.get("note") or "Drafter returned FAIL", "repair_notes": repair_notes}
        if dres["status"] == "HOLD" or dres["verdict"] == "HOLD":
            return {"slug": slug, "state": "HOLD", "note": dres.get("note", ""), "repair_notes": repair_notes}

        ok1, verdict1, sha1, err1 = await verify_stage1_node(slug, dres["sha256"])
        if not ok1:
            repairs += 1
            repair_notes.append(f"Stage 1 ({summarize_gate_error(err1)})")
            dres = await agent(
                prompt=build_sleep_drafter_prompt(node, layer_label=layer_label, today=today, origins=origins, repair_error=err1),
                schema=DRAFTER_SCHEMA,
                role=f"Drafter Repair ({layer_label}): {slug}",
                type_name=drafter_type,
                workspace="inherit",
                model=agent_model,
            )
            if dres["status"] == "FAIL":
                return {"slug": slug, "state": "FAIL", "error": dres.get("note") or "Drafter repair returned FAIL", "repair_notes": repair_notes}
            if dres["status"] == "HOLD" or dres["verdict"] == "HOLD":
                return {"slug": slug, "state": "HOLD", "note": dres.get("note", ""), "repair_notes": repair_notes}
            ok1, verdict1, sha1, err1 = await verify_stage1_node(slug, dres["sha256"])
            if not ok1:
                return {"slug": slug, "state": "FAIL", "error": err1, "repair_notes": repair_notes}

        if verdict1 == "NO_DELTA":
            return {
                "slug": slug,
                "state": "DONE",
                "verdict": "NO_DELTA",
                "sha256": sha1,
                "restater_slugs": [],
                "repairs": repairs,
                "repair_notes": repair_notes,
            }

        # Stage 2: Translator (DELTA nodes only, up to 2 REOPEN_STAGE1 cycles)
        en_sha = sha1
        for round_idx in range(3):
            tres = await agent(
                prompt=build_translator_prompt(slug, en_sha=en_sha, today=today),
                schema=TRANSLATOR_SCHEMA,
                role=f"Translator ({layer_label}): {slug}",
                type_name=translator_type,
                workspace="inherit",
                model=agent_model,
            )
            if tres["status"] == "REOPEN_STAGE1":
                if round_idx >= 2:
                    return {
                        "slug": slug,
                        "state": "FAIL",
                        "error": f"Exceeded max REOPEN_STAGE1 cycles (t_items={tres.get('t_items')})",
                        "repair_notes": repair_notes,
                    }
                dres = await agent(
                    prompt=build_sleep_drafter_prompt(node, layer_label=layer_label, today=today, origins=origins, reopen_t_items=True),
                    schema=DRAFTER_SCHEMA,
                    role=f"Drafter Reopen ({layer_label}): {slug}",
                    type_name=drafter_type,
                    workspace="inherit",
                    model=agent_model,
                )
                if dres["status"] == "FAIL":
                    return {"slug": slug, "state": "FAIL", "error": dres.get("note") or "Reopened Drafter returned FAIL", "repair_notes": repair_notes}
                if dres["status"] == "HOLD" or dres["verdict"] == "HOLD":
                    return {"slug": slug, "state": "HOLD", "note": dres.get("note", ""), "repair_notes": repair_notes}
                ok1, verdict1, en_sha_new, err1 = await verify_stage1_node(slug, dres["sha256"])
                if not ok1:
                    return {"slug": slug, "state": "FAIL", "error": f"Reopened Stage 1 failed: {err1}", "repair_notes": repair_notes}
                if verdict1 == "NO_DELTA":
                    return {
                        "slug": slug,
                        "state": "DONE",
                        "verdict": "NO_DELTA",
                        "sha256": en_sha_new,
                        "restater_slugs": [],
                        "repairs": repairs,
                        "repair_notes": repair_notes,
                    }
                en_sha = en_sha_new
                continue

            if tres["status"] == "HOLD":
                return {"slug": slug, "state": "HOLD", "note": tres.get("note", ""), "repair_notes": repair_notes}
            if tres["status"] == "FAIL":
                return {"slug": slug, "state": "FAIL", "error": tres.get("note") or "Translator returned FAIL", "repair_notes": repair_notes}

            ok2, verdict2, zh_sha, err2 = await verify_stage2_node(slug, tres["sha256"])
            if not ok2:
                repairs += 1
                repair_notes.append(f"Stage 2 ({summarize_gate_error(err2)})")
                tres = await agent(
                    prompt=build_translator_prompt(slug, en_sha=en_sha, today=today, repair_error=err2),
                    schema=TRANSLATOR_SCHEMA,
                    role=f"Translator Repair ({layer_label}): {slug}",
                    type_name=translator_type,
                    workspace="inherit",
                    model=agent_model,
                )
                if tres["status"] == "HOLD":
                    return {"slug": slug, "state": "HOLD", "note": tres.get("note", ""), "repair_notes": repair_notes}
                if tres["status"] != "PASS":
                    return {
                        "slug": slug,
                        "state": "FAIL",
                        "error": f"Translator repair returned {tres['status']}: {tres.get('note', '')}",
                        "repair_notes": repair_notes,
                    }
                ok2, verdict2, zh_sha, err2 = await verify_stage2_node(slug, tres["sha256"])
                if not ok2:
                    return {"slug": slug, "state": "FAIL", "error": err2, "repair_notes": repair_notes}

            restater_entries = parse_restater_entries_from_notes(slug, root=ROOT)
            return {
                "slug": slug,
                "state": "DONE",
                "verdict": verdict2,
                "priors": list(node.get("priors") or []),
                "en_sha256": en_sha,
                "zh_sha256": zh_sha,
                "restater_slugs": [e["slug"] for e in restater_entries],
                "restater_entries": restater_entries,
                "repairs": repairs,
                "repair_notes": repair_notes,
            }

        return {"slug": slug, "state": "FAIL", "error": "Unexpected Stage 2 loop exit", "repair_notes": repair_notes}


async def safe_run_sleep_node(
    node: dict,
    sem: asyncio.Semaphore,
    *,
    layer_label: str,
    origins: list[tuple[str, str]],
    drafter_type: str,
    translator_type: str,
    agent_model: str,
) -> dict:
    try:
        return await run_sleep_node(
            node,
            sem,
            layer_label=layer_label,
            origins=origins,
            drafter_type=drafter_type,
            translator_type=translator_type,
            agent_model=agent_model,
        )
    except Exception as exc:
        return {
            "slug": node["slug"],
            "state": "FAIL",
            "error": f"{type(exc).__name__}: {exc}",
            "repair_notes": [],
        }


async def run_layer_stage3(
    layer_label: str,
    origins: list[tuple[str, str]],
    completed_nodes: list[dict],
    hold_nodes: list[dict],
    failed_nodes: list[dict],
) -> dict:
    section_prefix = f"## {layer_label} ("
    for r in hold_nodes:
        upsert_wave_checkbox(section_prefix, r["slug"], "HOLD — awaiting Operator", root=ROOT)

    layer_problems: list[str] = []
    for r in failed_nodes:
        notes = r.get("repair_notes") or []
        prefix = f"[{'; '.join(notes)}] " if notes else ""
        layer_problems.append(f"{layer_label}/{r['slug']}: {prefix}{summarize_gate_error(r['error'])}")
    for r in hold_nodes:
        notes = r.get("repair_notes") or []
        if notes:
            layer_problems.append(f"{layer_label}/{r['slug']}: {'; '.join(notes)} before HOLD")
    for r in completed_nodes:
        if r.get("repairs", 0) > 0:
            notes = r.get("repair_notes") or []
            detail = "; ".join(notes) if notes else f"required {r['repairs']} repair pass(es)"
            layer_problems.append(f"{layer_label}/{r['slug']}: {detail}")

    completed_slugs = [r["slug"] for r in completed_nodes]
    delta_nodes = [r for r in completed_nodes if r["verdict"] != "NO_DELTA"]
    delta_slugs = [r["slug"] for r in delta_nodes]
    no_delta_slugs = [r["slug"] for r in completed_nodes if r["verdict"] == "NO_DELTA"]
    commit_sha = "none"
    deploy_run_id: str | None = None

    if completed_slugs:
        await run_cmd(["python3", "scripts/check-signoffs.py", *completed_slugs], check=True)
        if delta_slugs:
            pre_dirty = await prepare_stage3_git_snapshot(root=ROOT)
            await run_cmd(["python3", "scripts/interleave-post.py", *delta_slugs], check=True)
            await run_cmd(["python3", "scripts/audit-post.py", *delta_slugs], check=True)
            await run_cmd(["python3", "scripts/audit-book.py"], check=True)
            await run_cmd(["node", "build.mjs"], check=True)
            await run_cmd(["node", "scripts/project-posts-graph.mjs"], check=True)

            stage_paths = await stage_stage3_paths(delta_slugs, pre_dirty, root=ROOT)
            if stage_paths:
                origins_tag = ", ".join(s for s, _ in origins[:2])
                if len(origins) > 2:
                    origins_tag += ", ..."
                slug_summary = ", ".join(delta_slugs[:3])
                if len(delta_slugs) > 3:
                    slug_summary = f"refine {len(delta_slugs)} nodes ({slug_summary}, ...)"
                await run_cmd(
                    ["git", "commit", "-m", f"Sleep {layer_label} (N={origins_tag}): {slug_summary}"],
                    check=True,
                )
                commit_sha = await push_with_bounded_rebase(
                    root=ROOT,
                    reverify_site=True,
                    label=f"Sleep {layer_label}",
                )

        for r in completed_nodes:
            if r["verdict"] == "NO_DELTA":
                upsert_wave_checkbox(section_prefix, r["slug"], "x", " (NO_DELTA)", root=ROOT)
            else:
                v_low = r["verdict"].lower()
                mode_tag = (
                    "propagates: core"
                    if "propagates: core" in v_low
                    else ("propagates" if "propagates" in v_low else "terminal")
                )
                upsert_wave_checkbox(
                    section_prefix,
                    r["slug"],
                    "x",
                    f" (DELTA {commit_sha}; {mode_tag})",
                    root=ROOT,
                )

        if delta_slugs and commit_sha != "none":
            deploy_run_id, deploy_problems = await watch_and_verify_deploy(
                commit_sha,
                delta_slugs,
                label=layer_label,
                root=ROOT,
            )
            layer_problems.extend(deploy_problems)

    propagating = [
        {
            "slug": r["slug"],
            "commit_sha": commit_sha,
            "priors": list(r.get("priors") or []),
            "restater_slugs": r.get("restater_slugs", []),
            "restater_entries": r.get("restater_entries"),
            "propagates_core": "propagates: core" in r["verdict"].lower(),
        }
        for r in delta_nodes
        if "propagates" in r["verdict"].lower() and commit_sha != "none"
    ]
    same_layer_deltas = (
        {
            r["slug"]: {"commit_sha": commit_sha, "priors": list(r.get("priors") or [])}
            for r in delta_nodes
        }
        if commit_sha != "none"
        else {}
    )
    return {
        "layer": layer_label,
        "delta_slugs": delta_slugs,
        "no_delta_slugs": no_delta_slugs,
        "propagating": propagating,
        "same_layer_deltas": same_layer_deltas,
        "commit": commit_sha,
        "deploy_run": deploy_run_id,
        "problems": layer_problems,
    }


async def run_sleep_book_node(
    book_slug: str,
    todo_items: list[str],
    origins: list[tuple[str, str]],
    *,
    drafter_type: str,
    translator_type: str,
    agent_model: str,
) -> dict:
    today = datetime.now().strftime("%Y-%m-%d")
    if (ROOT / "work" / "_wake" / "interrupt").exists():
        return {"slug": book_slug, "state": "SKIPPED_FOR_WAKE"}

    shutil.rmtree(ROOT / "work" / book_slug, ignore_errors=True)
    (ROOT / "work" / book_slug).mkdir(parents=True, exist_ok=True)
    repairs = 0
    repair_notes: list[str] = []

    dres = await agent(
        prompt=build_sleep_book_drafter_prompt(book_slug, todo_items, origins, today=today),
        schema=DRAFTER_SCHEMA,
        role=f"Drafter (Sleep Book Sync): {book_slug}",
        type_name=drafter_type,
        workspace="inherit",
        model=agent_model,
    )
    if dres["status"] == "FAIL":
        return {"slug": book_slug, "state": "FAIL", "error": dres.get("note") or "Book Drafter FAIL", "repair_notes": repair_notes}
    if dres["status"] == "HOLD" or dres["verdict"] == "HOLD":
        return {"slug": book_slug, "state": "HOLD", "note": dres.get("note", ""), "repair_notes": repair_notes}

    ok1, verdict1, sha1, err1 = await verify_stage1_node(book_slug, dres["sha256"])
    if not ok1:
        repairs += 1
        repair_notes.append(f"Stage 1 ({summarize_gate_error(err1)})")
        dres = await agent(
            prompt=build_sleep_book_drafter_prompt(book_slug, todo_items, origins, today=today, repair_error=err1),
            schema=DRAFTER_SCHEMA,
            role=f"Drafter Repair (Sleep Book Sync): {book_slug}",
            type_name=drafter_type,
            workspace="inherit",
            model=agent_model,
        )
        if dres["status"] == "FAIL":
            return {"slug": book_slug, "state": "FAIL", "error": dres.get("note") or "Book Drafter repair FAIL", "repair_notes": repair_notes}
        if dres["status"] == "HOLD" or dres["verdict"] == "HOLD":
            return {"slug": book_slug, "state": "HOLD", "note": dres.get("note", ""), "repair_notes": repair_notes}
        ok1, verdict1, sha1, err1 = await verify_stage1_node(book_slug, dres["sha256"])
        if not ok1:
            return {"slug": book_slug, "state": "FAIL", "error": err1, "repair_notes": repair_notes}

    if verdict1 == "NO_DELTA":
        return {
            "slug": book_slug,
            "state": "DONE",
            "verdict": "NO_DELTA",
            "sha256": sha1,
            "repairs": repairs,
            "repair_notes": repair_notes,
        }

    en_sha = sha1
    for round_idx in range(3):
        tres = await agent(
            prompt=build_translator_prompt(book_slug, en_sha=en_sha, today=today),
            schema=TRANSLATOR_SCHEMA,
            role=f"Translator (Sleep Book Sync): {book_slug}",
            type_name=translator_type,
            workspace="inherit",
            model=agent_model,
        )
        if tres["status"] == "REOPEN_STAGE1":
            if round_idx >= 2:
                return {"slug": book_slug, "state": "FAIL", "error": f"Exceeded max REOPEN_STAGE1 cycles (t_items={tres.get('t_items')})", "repair_notes": repair_notes}
            dres = await agent(
                prompt=build_sleep_book_drafter_prompt(book_slug, todo_items, origins, today=today, reopen_t_items=True),
                schema=DRAFTER_SCHEMA,
                role=f"Drafter Reopen (Sleep Book Sync): {book_slug}",
                type_name=drafter_type,
                workspace="inherit",
                model=agent_model,
            )
            if dres["status"] == "FAIL":
                return {"slug": book_slug, "state": "FAIL", "error": dres.get("note") or "Reopened Book Drafter FAIL", "repair_notes": repair_notes}
            if dres["status"] == "HOLD" or dres["verdict"] == "HOLD":
                return {"slug": book_slug, "state": "HOLD", "note": dres.get("note", ""), "repair_notes": repair_notes}
            ok1, verdict1, en_sha_new, err1 = await verify_stage1_node(book_slug, dres["sha256"])
            if not ok1:
                return {"slug": book_slug, "state": "FAIL", "error": f"Reopened Stage 1 failed: {err1}", "repair_notes": repair_notes}
            if verdict1 == "NO_DELTA":
                return {"slug": book_slug, "state": "DONE", "verdict": "NO_DELTA", "sha256": en_sha_new, "repairs": repairs, "repair_notes": repair_notes}
            en_sha = en_sha_new
            continue

        if tres["status"] == "HOLD":
            return {"slug": book_slug, "state": "HOLD", "note": tres.get("note", ""), "repair_notes": repair_notes}
        if tres["status"] == "FAIL":
            return {"slug": book_slug, "state": "FAIL", "error": tres.get("note") or "Book Translator FAIL", "repair_notes": repair_notes}

        ok2, verdict2, zh_sha, err2 = await verify_stage2_node(book_slug, tres["sha256"])
        if not ok2:
            repairs += 1
            repair_notes.append(f"Stage 2 ({summarize_gate_error(err2)})")
            tres = await agent(
                prompt=build_translator_prompt(book_slug, en_sha=en_sha, today=today, repair_error=err2),
                schema=TRANSLATOR_SCHEMA,
                role=f"Translator Repair (Sleep Book Sync): {book_slug}",
                type_name=translator_type,
                workspace="inherit",
                model=agent_model,
            )
            if tres["status"] == "HOLD":
                return {"slug": book_slug, "state": "HOLD", "note": tres.get("note", ""), "repair_notes": repair_notes}
            if tres["status"] != "PASS":
                return {"slug": book_slug, "state": "FAIL", "error": f"Book Translator repair returned {tres['status']}", "repair_notes": repair_notes}
            ok2, verdict2, zh_sha, err2 = await verify_stage2_node(book_slug, tres["sha256"])
            if not ok2:
                return {"slug": book_slug, "state": "FAIL", "error": err2, "repair_notes": repair_notes}

        return {
            "slug": book_slug,
            "state": "DONE",
            "verdict": verdict2,
            "en_sha256": en_sha,
            "zh_sha256": zh_sha,
            "repairs": repairs,
            "repair_notes": repair_notes,
        }

    return {"slug": book_slug, "state": "FAIL", "error": "Unexpected Stage 2 loop exit", "repair_notes": repair_notes}


async def run_sleep_book_sync(
    origins: list[tuple[str, str]],
    *,
    drafter_type: str,
    translator_type: str,
    agent_model: str,
    problems: list[str],
) -> tuple[str | None, dict | None, list[dict], list[dict]]:
    """Conditional final `_book:<name>` settlement strictly after `_post-wave-sweep` settles.

    Never adds `_book:<name>` to `## Visited` in `work/wave.md` so `/deep-sleep` Queue 2 still
    performs its full first-time audit across all book surfaces.
    """
    wave_path = ROOT / "work" / "wave.md"
    wave_text = wave_path.read_text(encoding="utf-8") if wave_path.is_file() else ""
    existing_sync = parse_sleep_book_sync_from_wave(wave_text)
    pending_from_wave = [it["slug"] for it in existing_sync if not it["checked"] and not it["hold"]]
    todo_by_book = collect_sleep_book_todos(root=ROOT)
    book_targets: list[str] = list(dict.fromkeys(pending_from_wave + list(todo_by_book.keys())))
    if not book_targets:
        return None, None, [], []

    phase(f"Sleep Book Sync ({len(book_targets)} surface(s))")
    section_prefix = "## Sleep Book Sync ("
    append_layer_section("Sleep Book Sync", [{"slug": b, "priors": []} for b in book_targets], root=ROOT)

    completed_books: list[dict] = []
    hold_books: list[dict] = []
    failed_books: list[dict] = []
    skipped = False

    for b_slug in book_targets:
        if (ROOT / "work" / "_wake" / "interrupt").exists() or not wave_matches_origins(origins, root=ROOT):
            skipped = True
            break
        try:
            res = await run_sleep_book_node(
                b_slug,
                todo_by_book.get(b_slug, []),
                origins,
                drafter_type=drafter_type,
                translator_type=translator_type,
                agent_model=agent_model,
            )
        except Exception as exc:
            res = {"slug": b_slug, "state": "FAIL", "error": f"{type(exc).__name__}: {exc}", "repair_notes": []}

        if res["state"] == "SKIPPED_FOR_WAKE":
            skipped = True
            break
        if res["state"] == "HOLD":
            upsert_wave_checkbox(section_prefix, b_slug, "HOLD — awaiting Operator", root=ROOT)
            hold_books.append(res)
        elif res["state"] == "FAIL":
            failed_books.append(res)
        else:
            completed_books.append(res)

    for r in failed_books:
        notes = r.get("repair_notes") or []
        prefix = f"[{'; '.join(notes)}] " if notes else ""
        problems.append(f"Sleep Book Sync/{r['slug']}: {prefix}{summarize_gate_error(r['error'])}")
    for r in completed_books:
        if r.get("repairs", 0) > 0:
            notes = r.get("repair_notes") or []
            detail = "; ".join(notes) if notes else f"required {r['repairs']} repair pass(es)"
            problems.append(f"Sleep Book Sync/{r['slug']}: {detail}")

    completed_slugs = [r["slug"] for r in completed_books]
    delta_books = [r["slug"] for r in completed_books if r["verdict"] != "NO_DELTA"]
    no_delta_books = [r["slug"] for r in completed_books if r["verdict"] == "NO_DELTA"]
    commit_sha = "none"
    deploy_run_id: str | None = None

    if completed_slugs:
        await run_cmd(["python3", "scripts/check-signoffs.py", *completed_slugs], check=True)
        if delta_books:
            pre_dirty = await prepare_stage3_git_snapshot(root=ROOT)
            await run_cmd(["python3", "scripts/interleave-post.py", *delta_books], check=True)
            await run_cmd(["python3", "scripts/audit-book.py"], check=True)
            await run_cmd(["node", "build.mjs"], check=True)
            await run_cmd(["node", "scripts/project-posts-graph.mjs"], check=True)
            stage_paths = await stage_stage3_paths(delta_books, pre_dirty, root=ROOT)
            if stage_paths:
                origins_tag = ", ".join(s for s, _ in origins[:2])
                if len(origins) > 2:
                    origins_tag += ", ..."
                book_summary = ", ".join(b[6:] for b in delta_books)
                await run_cmd(
                    ["git", "commit", "-m", f"Sleep Book Sync (N={origins_tag}): {book_summary}"],
                    check=True,
                )
                commit_sha = await push_with_bounded_rebase(
                    root=ROOT,
                    reverify_site=True,
                    label="Sleep Book Sync",
                )

        for r in completed_books:
            if r["verdict"] == "NO_DELTA":
                upsert_wave_checkbox(section_prefix, r["slug"], "x", " (NO_DELTA)", root=ROOT)
            else:
                upsert_wave_checkbox(section_prefix, r["slug"], "x", f" (DELTA {commit_sha}; terminal)", root=ROOT)

        if delta_books and commit_sha != "none":
            deploy_run_id, deploy_problems = await watch_and_verify_deploy(
                commit_sha,
                delta_books,
                label="Sleep Book Sync",
                root=ROOT,
            )
            problems.extend(deploy_problems)

    summary = {
        "targets": book_targets,
        "delta_books": delta_books,
        "no_delta_books": no_delta_books,
        "commit": commit_sha,
        "deploy_run": deploy_run_id,
    }
    log(f"Sleep Book Sync: delta={delta_books}, no_delta={no_delta_books}, commit={commit_sha}")
    halt = (
        "HOLD" if hold_books
        else "NODE_FAILURE" if failed_books
        else "PAUSED_FOR_WAKE" if skipped
        else None
    )
    return halt, summary, hold_books, failed_books


async def run_conditional_sleep_recap(
    primary_origin: str,
    problems: list[str],
    *,
    recap_type: str,
    agent_model: str,
) -> tuple[int, list[str], str | None, str | None, bool]:
    if any(is_quota_exhaustion_error(p) for p in problems):
        if "log" in globals() and callable(globals()["log"]):
            log(f"/sleep ({primary_origin}): provider quota exhausted (HTTP 429); skipping LLM Recap and halting cleanly")
        return 0, [], None, None, True
    recap_log = f"work/_logs/sleep-{primary_origin}-recap.md"
    protected_prefix_before = snapshot_protected_prefixes(root=ROOT)
    today = datetime.now().strftime("%Y-%m-%d")
    try:
        recap_res = await agent(
            prompt=(
                f"Conditional `/sleep` `/recap` for `{primary_origin}` in `{ROOT}` per `docs/charters/recap.md` and `docs/wave-refinement-plan.md` §4.5.\n"
                f"- Confirmed problem(s): {'; '.join(problems)}\n"
                f"- Inspect affected `work/<slug>/` workspaces and `work/wave.md` strictly on a need-to-know basis against `/Users/jingliang/.gemini/config/plugins/ontological-clarity/skills/ontological-clarity/SKILL.md`.\n"
                f"- Write the concise report, sha256 table of any modified files, open_issues count, and `RECAP: confirmed (log: {recap_log}, files: <N>, date: {today})` to `{recap_log}`.\n"
                "- Do NOT run `git commit`, `git push`, or delete `work/` directories (the workflow commits verified tracked files).\n"
                "**Mandatory completion rule:** Call `finish` matching the schema (`status`: `\"PASS\"` or `\"OPEN_ISSUES\"`, `open_issues`, `log`, `modified_files`, `summary`). Do NOT call `send_message`."
            ),
            schema=RECAP_SCHEMA,
            role=f"Recap (/sleep): {primary_origin}",
            type_name=recap_type,
            workspace="inherit",
            model=agent_model,
        )
    except Exception as exc:
        quota_hit = is_quota_exhaustion_error(str(exc))
        cleanup_crashed_recap_stub(recap_log, exc, quota=quota_hit, root=ROOT)
        if quota_hit:
            if "log" in globals() and callable(globals()["log"]):
                log(f"/sleep recap ({primary_origin}) hit HTTP 429 quota exhaustion; cleared IN_PROGRESS stub and halting cleanly")
            return 0, [], None, None, True
        return 1, [], recap_log, f"/sleep recap crashed: {type(exc).__name__}: {exc}", False

    open_issues = int(recap_res["open_issues"])
    reported_files = recap_res.get("modified_files")
    protected_hits = await detect_protected_outer_anchor_changes(
        reported_files,
        root=ROOT,
        prefix_snapshot_before=protected_prefix_before,
    )
    if protected_hits:
        open_issues = max(open_issues, 1)
        guard_note = (
            f"Outer-Anchor Guard refused silent auto-commit/push for /sleep recap ({primary_origin}): "
            f"protected outer-anchor path(s) touched: {', '.join(protected_hits)}."
        )
        recap_path = ROOT / recap_log
        recap_path.parent.mkdir(parents=True, exist_ok=True)
        with recap_path.open("a", encoding="utf-8") as fh:
            fh.write(
                f"\n## Outer-Anchor Guard Halt (`STATUS: OPEN_ISSUES`)\n\n"
                f"- **Status:** `STATUS: OPEN_ISSUES` (`open_issues={open_issues}`)\n"
                f"- **Protected Path(s):** {', '.join(f'`{p}`' for p in protected_hits)}\n"
            )
        return open_issues, protected_hits, recap_log, guard_note, False

    dirty_files, skipped_files = await filter_dirty_repo_commit_paths(reported_files, root=ROOT)
    if skipped_files and "log" in globals() and callable(globals()["log"]):
        log(f"/sleep recap: skipped non-repo/excluded path(s): {', '.join(skipped_files)}")
    if open_issues == 0 and dirty_files:
        await run_cmd(["git", "add", "--", *dirty_files], cwd=ROOT, check=True)
        await run_cmd(["git", "commit", "-m", f"Recap (/sleep {primary_origin}): apply verified charter/spec fix"], cwd=ROOT, check=True)
        await push_with_bounded_rebase(
            root=ROOT,
            reverify_site=True,
            label=f"Sleep recap ({primary_origin})",
        )
    return open_issues, [], recap_log, None, False


async def execute_layer_ripple(
    initial_label: str,
    initial_nodes: list[dict],
    *,
    origins: list[tuple[str, str]],
    evaluated: set[tuple[str, str]],
    visited_sleep: set[str],
    slug_eval_counts: dict[str, int],
    prior_layer_of_slug: dict[str, str],
    prior_commit_layer: dict[tuple[str, str], str],
    latest_commit_of_slug: dict[str, str],
    wave_deltas: list[str],
    wave_no_deltas: list[str],
    layers_summary: list[dict],
    problems: list[str],
    surprise_evaluations: list[dict],
    concurrency_override: object,
    drafter_type: str,
    translator_type: str,
    recap_type: str,
    agent_model: str,
    initial_hop: int = 1,
    initial_consecutive_surprises: int = 0,
    initial_last_surprise_log: str | None = None,
    extended_hop_cue: int = SURPRISE_EXTENDED_HOP,
    ignore_convergence_gate: bool = False,
    round_deltas: list[str] | None = None,
) -> tuple[str | None, list[dict], list[dict], dict | None]:
    """Run L_k ripple from `initial_nodes` until `DELTA_k^propagates = ∅` or halt."""
    cur_label = initial_label
    cur_nodes = initial_nodes
    cur_hop = max(1, initial_hop)
    consecutive_surprises = max(0, initial_consecutive_surprises)
    last_surprise_log: str | None = initial_last_surprise_log
    origin_slugs = [slug for slug, _ in origins]
    primary_origin = origin_slugs[0]

    while cur_nodes:
        if (ROOT / "work" / "_wake" / "interrupt").exists() or not wave_matches_origins(origins, root=ROOT):
            return "PAUSED_FOR_WAKE", [], [], None
        mismatches = check_charter_hashes(drafter_type, translator_type, recap_type, root=ROOT)
        if mismatches:
            return f"CHARTER_CHANGED:{mismatches}", [], [], None

        w = (
            max(1, int(concurrency_override))
            if concurrency_override is not None and str(concurrency_override).strip() != ""
            else derive_concurrency(len(cur_nodes))
        )
        phase(f"{cur_label} ({len(cur_nodes)} nodes, W={w})")
        cur_target_slugs = {n["slug"] for n in cur_nodes}
        for n in cur_nodes:
            prev_tag = prior_layer_of_slug.get(n["slug"])
            if prev_tag:
                archive_prior_workspace(n["slug"], prev_tag, root=ROOT)
        for n in cur_nodes:
            n["prior_notes"] = resolve_prior_notes_paths(
                n.get("priors") or [],
                prior_commit_layer,
                cur_target_slugs,
                prior_layer_of_slug=prior_layer_of_slug,
                root=ROOT,
            )
        sem = asyncio.Semaphore(w)
        node_results = await parallel(
            cur_nodes,
            lambda n: safe_run_sleep_node(
                n,
                sem,
                layer_label=cur_label,
                origins=origins,
                drafter_type=drafter_type,
                translator_type=translator_type,
                agent_model=agent_model,
            ),
        )

        completed_nodes = [r for r in node_results if r["state"] == "DONE"]
        hold_nodes = [r for r in node_results if r["state"] == "HOLD"]
        failed_nodes = [r for r in node_results if r["state"] == "FAIL"]
        skipped_nodes = [r for r in node_results if r["state"] == "SKIPPED_FOR_WAKE"]

        s3 = await run_layer_stage3(
            cur_label,
            origins,
            completed_nodes,
            hold_nodes,
            failed_nodes,
        )
        layers_summary.append(s3)
        problems.extend(s3["problems"])
        for s in s3["delta_slugs"]:
            record_wave_outcome(s, is_delta=True, wave_deltas=wave_deltas, wave_no_deltas=wave_no_deltas)
            if round_deltas is not None and s not in round_deltas:
                round_deltas.append(s)
            if s3["commit"] != "none":
                sha_low = s3["commit"].lower()
                prior_commit_layer[(s, sha_low)] = cur_label
                latest_commit_of_slug[s] = sha_low
        for s in s3["no_delta_slugs"]:
            record_wave_outcome(s, is_delta=False, wave_deltas=wave_deltas, wave_no_deltas=wave_no_deltas)
        for r in completed_nodes:
            prior_layer_of_slug[r["slug"]] = cur_label
            slug_eval_counts[r["slug"]] = slug_eval_counts.get(r["slug"], 0) + 1

        # Include any nodes in cur_label that already completed as DELTA (propagates) before a resume
        propagating_all = list(s3["propagating"])
        prop_seen = {p["slug"] for p in propagating_all}
        same_layer_deltas = dict(s3.get("same_layer_deltas") or {})
        cur_layer_total = len(cur_nodes)
        for lyr in parse_sleep_layers_from_wave((ROOT / "work" / "wave.md").read_text(encoding="utf-8")):
            if lyr["label"] == cur_label:
                cur_layer_total = max(len(lyr["items"]), len(cur_nodes))
                for it in lyr["items"]:
                    if it["checked"] and it["delta_sha"]:
                        same_layer_deltas.setdefault(
                            it["slug"],
                            {"commit_sha": it["delta_sha"], "priors": list(it["priors"])},
                        )
                    if it["checked"] and it["propagates"] and it["delta_sha"] and it["slug"] not in prop_seen:
                        prop_seen.add(it["slug"])
                        r_entries = parse_restater_entries_from_notes(
                            it["slug"], src_layer_tag=cur_label, prefer_live=True, root=ROOT
                        )
                        propagating_all.append(
                            {
                                "slug": it["slug"],
                                "commit_sha": it["delta_sha"],
                                "priors": list(it["priors"]),
                                "restater_slugs": [e["slug"] for e in r_entries],
                                "restater_entries": r_entries,
                                "propagates_core": it.get("propagates_core", False),
                            }
                        )

        log(
            f"{cur_label}: delta={len(s3['delta_slugs'])}, no_delta={len(s3['no_delta_slugs'])}, "
            f"propagating={len(propagating_all)}, hold={len(hold_nodes)}, failed={len(failed_nodes)}, commit={s3['commit']}"
        )

        if hold_nodes:
            return "HOLD", hold_nodes, failed_nodes, None
        if failed_nodes:
            return "NODE_FAILURE", hold_nodes, failed_nodes, None
        if skipped_nodes or (ROOT / "work" / "_wake" / "interrupt").exists():
            return "PAUSED_FOR_WAKE", hold_nodes, failed_nodes, None

        if cur_label == "L1" and retire_carry_over_after_l1(root=ROOT):
            log("Retired work/carry-over.md -> work/_plan-consolidation/carry-over-consumed.md after L1 settlement")

        if not propagating_all:
            break

        await run_cmd(["node", "scripts/project-posts-graph.mjs"], check=True)
        graph_maps = load_graph_maps(root=ROOT)
        skipped_siblings: list[str] = []
        next_nodes = compute_next_layer(
            propagating_all,
            graph_maps,
            evaluated,
            same_layer_deltas=same_layer_deltas,
            root=ROOT,
            skipped_out=skipped_siblings,
        )
        if skipped_siblings:
            log(f"{cur_label} -> next layer: skipped {len(skipped_siblings)} co-moving sibling pair(s) via strict-AND filter")
        if not next_nodes:
            break

        next_l_num = max_l_num_in_wave((ROOT / "work" / "wave.md").read_text(encoding="utf-8")) + 1
        next_label = f"L{next_l_num}"
        next_hop = cur_hop + 1

        if not ignore_convergence_gate:
            surprise = detect_convergence_surprise(
                next_nodes,
                cur_label=cur_label,
                cur_node_count=cur_layer_total,
                next_label=next_label,
                next_hop=next_hop,
                origin_slugs=origin_slugs,
                slug_eval_counts=slug_eval_counts,
                extended_hop_cue=extended_hop_cue,
            )
            if surprise is None:
                consecutive_surprises = 0
                last_surprise_log = None
            else:
                phase(f"Convergence surprise evaluation (before {next_label})")
                log(f"Convergence surprise before {next_label}: {'; '.join(surprise['cues'])}")
                ev_verdict, ev_detail = await evaluate_convergence_surprise(
                    primary_origin,
                    origins,
                    surprise,
                    propagating_all,
                    layers_summary,
                    cur_label=cur_label,
                    consecutive_surprises=consecutive_surprises,
                    last_surprise_log=last_surprise_log,
                    recap_type=recap_type,
                    agent_model=agent_model,
                    root=ROOT,
                )
                surprise_evaluations.append(ev_detail)
                if ev_verdict == "QUOTA_EXHAUSTED":
                    return "QUOTA_EXHAUSTED", [], [], ev_detail
                if ev_verdict != "PROCEED":
                    log(f"Convergence surprise before {next_label}: HOLD ({ev_detail.get('summary', '')})")
                    return "SURPRISE_HOLD", [], [], ev_detail
                consecutive_surprises += 1
                last_surprise_log = ev_detail.get("log")
                log(f"Convergence surprise before {next_label}: PROCEED ({ev_detail.get('summary', '')})")

        cur_label = next_label
        cur_hop = next_hop
        append_layer_section(cur_label, next_nodes, root=ROOT)
        for n in next_nodes:
            visited_sleep.add(n["slug"])
            for p_tok in n["priors"]:
                evaluated.add((n["slug"], p_tok))
        union_visited_in_wave([n["slug"] for n in next_nodes], root=ROOT)
        cur_nodes = next_nodes

    return None, [], [], None


async def main() -> dict:
    drafter_type = args["drafter_type"]
    translator_type = args["translator_type"]
    recap_type = args["recap_type"]
    concurrency_override = args.get("concurrency")
    agent_model = args.get("model", "inherit")
    raw_origins = args.get("origins")
    extended_hop_cue = max(2, int(args.get("extended_hop_cue", SURPRISE_EXTENDED_HOP)))
    ignore_convergence_gate = bool(args.get("ignore_convergence_gate", False))

    today = datetime.now().strftime("%Y-%m-%d")
    mismatches = check_charter_hashes(drafter_type, translator_type, recap_type, root=ROOT)
    if mismatches:
        return {"stop_reason": f"CHARTER_CHANGED:{mismatches}"}
    if (ROOT / "work" / "_wake" / "interrupt").exists():
        return {"stop_reason": "PAUSED_FOR_WAKE"}

    origins = await resolve_origins(raw_origins, root=ROOT)
    origin_slugs = [slug for slug, _ in origins]
    origin_tokens = [f"{slug}@{sha}" for slug, sha in origins]
    primary_origin = origin_slugs[0]
    wave_base_sha = origins[-1][1]

    # Step 0: Guard already-complete waves and auto-refresh unstarted stale origin SHAs
    # (cleanup via `--clean-sleep` runs strictly after post-/deep-sleep + /recap closeout).
    wave_path = ROOT / "work" / "wave.md"
    wave_text_pre = wave_path.read_text(encoding="utf-8") if wave_path.is_file() else ""
    existing_origins = parse_origins_from_wave(wave_text_pre) if wave_text_pre else []

    if wave_text_pre and existing_origins == origins and is_sleep_wave_complete(wave_text_pre):
        wave_shas = collect_wave_commit_shas(wave_text_pre)
        stale_origins = await find_stale_origins(origins, exclude_shas=wave_shas, root=ROOT)
        recent_commits = await list_post_commits_after(wave_shas, root=ROOT)
        return {
            "stop_reason": "ALREADY_COMPLETE",
            "origins": origin_tokens,
            "stale_origins": stale_origins,
            "recent_post_commits": recent_commits,
        }

    refreshed_origins: list[dict] = []
    if not raw_origins and wave_text_pre and existing_origins == origins and not has_checked_sleep_items(wave_text_pre):
        stale_unstarted = await find_stale_origins(origins, root=ROOT)
        if stale_unstarted:
            stale_map = {item["slug"]: item["head_sha"] for item in stale_unstarted}
            origins = [(o_slug, stale_map.get(o_slug, o_sha)) for o_slug, o_sha in origins]
            origin_slugs = [slug for slug, _ in origins]
            origin_tokens = [f"{slug}@{sha}" for slug, sha in origins]
            wave_base_sha = origins[-1][1]
            refreshed_origins = stale_unstarted
            if "log" in globals() and callable(globals()["log"]):
                desc = ", ".join(
                    f"{it['slug']}@{it['wave_sha']}->{it['head_sha']}" for it in refreshed_origins
                )
                log(f"Auto-refreshed unstarted origin SHA(s): {desc}")

    ensure_wave_initialized(origins, root=ROOT)
    wave_text = wave_path.read_text(encoding="utf-8")

    problems: list[str] = []
    layers_summary: list[dict] = []
    wave_deltas: list[str] = []
    wave_no_deltas: list[str] = []
    hold_nodes: list[dict] = []
    failed_nodes: list[dict] = []
    surprise_evaluations: list[dict] = []
    surprise_hold: dict | None = None
    evaluated: set[tuple[str, str]] = set()
    visited_sleep: set[str] = set(origin_slugs)
    slug_eval_counts: dict[str, int] = {}
    prior_layer_of_slug: dict[str, str] = {}
    prior_commit_layer: dict[tuple[str, str], str] = {}
    latest_commit_of_slug: dict[str, str] = {slug: sha.lower() for slug, sha in origins}

    # Seed state from existing work/wave.md layers if resuming
    existing_layers = parse_sleep_layers_from_wave(wave_text)
    last_checked_layer_for_slug: dict[str, str] = {}
    for lyr in existing_layers:
        for it in lyr["items"]:
            if it["checked"]:
                last_checked_layer_for_slug[it["slug"]] = lyr["label"]
    for lyr in existing_layers:
        for it in lyr["items"]:
            visited_sleep.add(it["slug"])
            it_priors = list(it["priors"])
            if not it_priors:
                notes_file = _resolve_layer_notes_path(
                    it["slug"],
                    src_layer_tag=lyr["label"],
                    prefer_live=(last_checked_layer_for_slug.get(it["slug"]) == lyr["label"]),
                    root=ROOT,
                )
                if notes_file.is_file():
                    nt = notes_file.read_text(encoding="utf-8", errors="replace")
                    for pm in re.finditer(r"\bPrior\s*[:：]([^\n]+)", nt, flags=re.IGNORECASE):
                        for om in ORIGIN_TOKEN_RE.finditer(pm.group(1)):
                            tok = f"{om.group(1)}@{om.group(2).lower()}"
                            if tok not in it_priors:
                                it_priors.append(tok)
            for p_tok in it_priors:
                evaluated.add((it["slug"], p_tok))
            if it["checked"]:
                prior_layer_of_slug[it["slug"]] = lyr["label"]
                slug_eval_counts[it["slug"]] = slug_eval_counts.get(it["slug"], 0) + 1
                if it["delta_sha"]:
                    sha_low = it["delta_sha"].lower()
                    prior_commit_layer[(it["slug"], sha_low)] = lyr["label"]
                    latest_commit_of_slug[it["slug"]] = sha_low
                    record_wave_outcome(
                        it["slug"],
                        is_delta=True,
                        wave_deltas=wave_deltas,
                        wave_no_deltas=wave_no_deltas,
                    )
                else:
                    record_wave_outcome(
                        it["slug"],
                        is_delta=False,
                        wave_deltas=wave_deltas,
                        wave_no_deltas=wave_no_deltas,
                    )

    sleep_section_prefix = "## Sleep Wave"

    # Step 1: Node 0 (_plan-consolidation) — strictly before _reverse-link-sweep
    if not is_wave_item_checked(wave_text, "_plan-consolidation"):
        if (ROOT / "work" / "_wake" / "interrupt").exists() or not wave_matches_origins(origins, root=ROOT):
            return {"stop_reason": "PAUSED_FOR_WAKE", "origins": origin_tokens}
        phase("Node 0: _plan-consolidation")
        shutil.rmtree(ROOT / "work" / "_plan-consolidation", ignore_errors=True)
        (ROOT / "work" / "_plan-consolidation").mkdir(parents=True, exist_ok=True)
        n0_res = await agent(
            prompt=build_node0_prompt(origins, today=today),
            schema=DRAFTER_SCHEMA,
            role="Drafter (Node 0): _plan-consolidation",
            type_name=drafter_type,
            workspace="inherit",
            model=agent_model,
        )
        if n0_res["status"] == "HOLD" or n0_res["verdict"] == "HOLD":
            upsert_wave_checkbox(sleep_section_prefix, "_plan-consolidation", "HOLD — awaiting Operator", root=ROOT)
            return {"stop_reason": "HOLD", "origins": origin_tokens, "hold_nodes": [{"slug": "_plan-consolidation", "note": n0_res.get("note", "")}]}
        if n0_res["status"] == "FAIL":
            return {"stop_reason": "NODE_FAILURE", "origins": origin_tokens, "failed_nodes": [{"slug": "_plan-consolidation", "error": n0_res.get("note", "Node 0 FAIL")}]}
        ok0, v0, _, err0 = await verify_stage1_sweep("_plan-consolidation", n0_res["sha256"])
        if not ok0:
            problems.append(f"_plan-consolidation: Stage 1 ({summarize_gate_error(err0)})")
            n0_res = await agent(
                prompt=build_node0_prompt(origins, today=today, repair_error=err0),
                schema=DRAFTER_SCHEMA,
                role="Drafter Repair (Node 0): _plan-consolidation",
                type_name=drafter_type,
                workspace="inherit",
                model=agent_model,
            )
            if n0_res["status"] == "HOLD" or n0_res["verdict"] == "HOLD":
                upsert_wave_checkbox(sleep_section_prefix, "_plan-consolidation", "HOLD — awaiting Operator", root=ROOT)
                return {"stop_reason": "HOLD", "origins": origin_tokens, "hold_nodes": [{"slug": "_plan-consolidation", "note": n0_res.get("note", "")}]}
            ok0, v0, _, err0 = await verify_stage1_sweep("_plan-consolidation", n0_res["sha256"])
            if not ok0:
                return {"stop_reason": "NODE_FAILURE", "origins": origin_tokens, "failed_nodes": [{"slug": "_plan-consolidation", "error": err0}]}

        if v0 != "NO_DELTA":
            update_wave_status("paused at Node 0 DELTA — apply work/_plan-consolidation/draft.md and resume /sleep", root=ROOT)
            return {
                "stop_reason": "NODE0_DELTA",
                "origins": origin_tokens,
                "draft": "work/_plan-consolidation/draft.md",
                "notes": "work/_plan-consolidation/notes.md",
                "problems": problems,
            }
        upsert_wave_checkbox(sleep_section_prefix, "_plan-consolidation", "x", " (NO_DELTA)", root=ROOT)
        log("Node 0 (_plan-consolidation): NO_DELTA")
        wave_text = wave_path.read_text(encoding="utf-8")

    # Step 2: Pre-Wave Reverse-Link Sweep (_reverse-link-sweep) — strictly after Node 0 signs off
    if not is_wave_item_checked(wave_text, "_reverse-link-sweep"):
        if (ROOT / "work" / "_wake" / "interrupt").exists() or not wave_matches_origins(origins, root=ROOT):
            return {"stop_reason": "PAUSED_FOR_WAKE", "origins": origin_tokens}
        mismatches = check_charter_hashes(drafter_type, translator_type, recap_type, root=ROOT)
        if mismatches:
            return {"stop_reason": f"CHARTER_CHANGED:{mismatches}", "origins": origin_tokens}

        phase("Pre-wave reverse-link sweep")
        await run_cmd(["node", "scripts/project-posts-graph.mjs"], check=True)
        graph_maps = load_graph_maps(root=ROOT)

        union_links_out: set[str] = set()
        l1_priors_by_slug: dict[str, list[str]] = {}
        for o_slug, o_sha in origins:
            o_tok = f"{o_slug}@{o_sha}"
            for nb in graph_maps["links_out"].get(o_slug, []):
                if nb in origin_slugs:
                    continue
                union_links_out.add(nb)
                l1_priors_by_slug.setdefault(nb, [])
                if o_tok not in l1_priors_by_slug[nb]:
                    l1_priors_by_slug[nb].append(o_tok)

        exclude_pre = sorted(set(origin_slugs) | union_links_out)
        pre_dir = ROOT / "work" / "_reverse-link-sweep"
        shutil.rmtree(pre_dir, ignore_errors=True)
        pre_dir.mkdir(parents=True, exist_ok=True)
        cat_proc = await run_cmd(
            ["node", "scripts/project-posts-graph.mjs", "--catalog", "--exclude", *exclude_pre],
            check=True,
        )
        (pre_dir / "catalog.md").write_text(cat_proc.stdout, encoding="utf-8")

        pre_res = await agent(
            prompt=build_reverse_sweep_prompt(origins, today=today),
            schema=SWEEP_SCHEMA,
            role="Drafter: _reverse-link-sweep",
            type_name=drafter_type,
            workspace="inherit",
            model=agent_model,
        )
        if pre_res["status"] == "HOLD" or pre_res["verdict"] == "HOLD":
            upsert_wave_checkbox(sleep_section_prefix, "_reverse-link-sweep", "HOLD — awaiting Operator", root=ROOT)
            return {"stop_reason": "HOLD", "origins": origin_tokens, "hold_nodes": [{"slug": "_reverse-link-sweep", "note": pre_res.get("note", "")}]}
        if pre_res["status"] == "FAIL":
            return {"stop_reason": "NODE_FAILURE", "origins": origin_tokens, "failed_nodes": [{"slug": "_reverse-link-sweep", "error": pre_res.get("note", "Pre-wave sweep FAIL")}]}

        ok_pre, v_pre, _, err_pre = await verify_stage1_sweep("_reverse-link-sweep", pre_res["sha256"])
        if not ok_pre:
            problems.append(f"_reverse-link-sweep: Stage 1 ({summarize_gate_error(err_pre)})")
            pre_res = await agent(
                prompt=build_reverse_sweep_prompt(origins, today=today, repair_error=err_pre),
                schema=SWEEP_SCHEMA,
                role="Drafter Repair: _reverse-link-sweep",
                type_name=drafter_type,
                workspace="inherit",
                model=agent_model,
            )
            if pre_res["status"] == "HOLD" or pre_res["verdict"] == "HOLD":
                upsert_wave_checkbox(sleep_section_prefix, "_reverse-link-sweep", "HOLD — awaiting Operator", root=ROOT)
                return {"stop_reason": "HOLD", "origins": origin_tokens, "hold_nodes": [{"slug": "_reverse-link-sweep", "note": pre_res.get("note", "")}]}
            ok_pre, v_pre, _, err_pre = await verify_stage1_sweep("_reverse-link-sweep", pre_res["sha256"])
            if not ok_pre:
                return {"stop_reason": "NODE_FAILURE", "origins": origin_tokens, "failed_nodes": [{"slug": "_reverse-link-sweep", "error": err_pre}]}

        s_pre_slugs: list[str] = []
        l1_reasons_by_slug: dict[str, str] = {}
        if v_pre != "NO_DELTA":
            for cand in pre_res.get("candidates") or []:
                c_slug = str(cand.get("slug", "")).strip()
                if not c_slug or c_slug in origin_slugs or c_slug not in graph_maps["all_posts"]:
                    continue
                if c_slug not in s_pre_slugs:
                    s_pre_slugs.append(c_slug)
                c_priors = await resolve_sweep_prior_tokens(
                    cand.get("priors"),
                    latest_commit_of_slug,
                    graph_maps["all_posts"],
                    origin_tokens,
                    allowed_slugs=set(origin_slugs),
                    root=ROOT,
                )
                l1_priors_by_slug.setdefault(c_slug, [])
                for p_tok in c_priors:
                    if p_tok not in l1_priors_by_slug[c_slug]:
                        l1_priors_by_slug[c_slug].append(p_tok)
                c_reason = str(cand.get("reason") or "").strip()
                if c_reason and c_slug not in l1_reasons_by_slug:
                    l1_reasons_by_slug[c_slug] = c_reason

        pre_suffix = (
            f" (DELTA; `S_pre = {', '.join(s_pre_slugs)}`)"
            if s_pre_slugs
            else " (NO_DELTA; `S_pre = ∅`)"
        )
        upsert_wave_checkbox(sleep_section_prefix, "_reverse-link-sweep", "x", pre_suffix, root=ROOT)
        log(f"_reverse-link-sweep: S_pre={s_pre_slugs or '∅'}")

        ordered_l1 = sorted(
            l1_priors_by_slug.keys(),
            key=lambda s: (-graph_maps["out_degree"].get(s, 0), s),
        )
        l1_nodes = [
            {
                "slug": s,
                "priors": l1_priors_by_slug[s],
                **({"sweep_reason": l1_reasons_by_slug[s]} if s in l1_reasons_by_slug else {}),
            }
            for s in ordered_l1
        ]
        save_sweep_reasons("L1", l1_reasons_by_slug, root=ROOT)
        append_layer_section("L1", l1_nodes, root=ROOT)
        for n in l1_nodes:
            visited_sleep.add(n["slug"])
            for p_tok in n["priors"]:
                evaluated.add((n["slug"], p_tok))
        union_visited_in_wave(origin_slugs + ordered_l1, root=ROOT)
        wave_text = wave_path.read_text(encoding="utf-8")

    # Step 3: Execute recursive prior-driven DELTA wave across unchecked layers in work/wave.md
    existing_layers = parse_sleep_layers_from_wave(wave_text)
    pending_layer = None
    for lyr in existing_layers:
        unchecked = build_pending_layer_nodes(lyr, origin_tokens, root=ROOT)
        if unchecked:
            pending_layer = (lyr["label"], unchecked)
            break

    # If the last existing layer finished completely with DELTA (propagates) before a pause, expand Lk now
    halt_reason: str | None = None
    resume_consecutive_surprises = 0
    resume_last_surprise_log: str | None = None
    if pending_layer is None and existing_layers and not is_wave_item_checked(wave_text, "_post-wave-sweep"):
        last_lyr = existing_layers[-1]
        if all(it["checked"] or it["hold"] for it in last_lyr["items"]):
            last_same_layer_deltas = {
                it["slug"]: {"commit_sha": it["delta_sha"], "priors": list(it["priors"])}
                for it in last_lyr["items"]
                if it["checked"] and it["delta_sha"]
            }
            last_prop = []
            for it in last_lyr["items"]:
                if it["checked"] and it["propagates"] and it["delta_sha"]:
                    r_entries = parse_restater_entries_from_notes(
                        it["slug"], src_layer_tag=last_lyr["label"], prefer_live=True, root=ROOT
                    )
                    last_prop.append(
                        {
                            "slug": it["slug"],
                            "commit_sha": it["delta_sha"],
                            "priors": list(it["priors"]),
                            "restater_slugs": [e["slug"] for e in r_entries],
                            "restater_entries": r_entries,
                            "propagates_core": it.get("propagates_core", False),
                        }
                    )
            if last_prop:
                await run_cmd(["node", "scripts/project-posts-graph.mjs"], check=True)
                graph_maps = load_graph_maps(root=ROOT)
                skipped_resume: list[str] = []
                next_nodes = compute_next_layer(
                    last_prop,
                    graph_maps,
                    evaluated,
                    same_layer_deltas=last_same_layer_deltas,
                    root=ROOT,
                    skipped_out=skipped_resume,
                )
                if skipped_resume:
                    log(f"{last_lyr['label']} (resume) -> next layer: skipped {len(skipped_resume)} co-moving sibling pair(s) via strict-AND filter")
                if next_nodes:
                    next_l_num = max_l_num_in_wave(wave_text) + 1
                    next_label = f"L{next_l_num}"
                    next_hop = count_trailing_ripple_hops(existing_layers) + 1
                    proceed_resume = True
                    if not ignore_convergence_gate:
                        surprise = detect_convergence_surprise(
                            next_nodes,
                            cur_label=last_lyr["label"],
                            cur_node_count=len(last_lyr["items"]),
                            next_label=next_label,
                            next_hop=next_hop,
                            origin_slugs=origin_slugs,
                            slug_eval_counts=slug_eval_counts,
                            extended_hop_cue=extended_hop_cue,
                        )
                        if surprise is not None:
                            phase(f"Convergence surprise evaluation (resume before {next_label})")
                            log(f"Convergence surprise (resume) before {next_label}: {'; '.join(surprise['cues'])}")
                            ev_verdict, ev_detail = await evaluate_convergence_surprise(
                                primary_origin,
                                origins,
                                surprise,
                                last_prop,
                                layers_summary,
                                cur_label=last_lyr["label"],
                                consecutive_surprises=0,
                                last_surprise_log=None,
                                recap_type=recap_type,
                                agent_model=agent_model,
                                root=ROOT,
                            )
                            surprise_evaluations.append(ev_detail)
                            if ev_verdict == "QUOTA_EXHAUSTED":
                                halt_reason = "QUOTA_EXHAUSTED"
                                surprise_hold = ev_detail
                                proceed_resume = False
                            elif ev_verdict != "PROCEED":
                                halt_reason = "SURPRISE_HOLD"
                                surprise_hold = ev_detail
                                proceed_resume = False
                            else:
                                resume_consecutive_surprises = 1
                                resume_last_surprise_log = ev_detail.get("log")
                                log(f"Convergence surprise (resume) before {next_label}: PROCEED ({ev_detail.get('summary', '')})")
                    if proceed_resume:
                        append_layer_section(next_label, next_nodes, root=ROOT)
                        for n in next_nodes:
                            visited_sleep.add(n["slug"])
                            for p_tok in n["priors"]:
                                evaluated.add((n["slug"], p_tok))
                        union_visited_in_wave([n["slug"] for n in next_nodes], root=ROOT)
                        wave_text = wave_path.read_text(encoding="utf-8")
                        pending_layer = (next_label, next_nodes)

    if halt_reason is None and pending_layer is not None:
        p_label, p_nodes = pending_layer
        ripple_initial_hop = count_trailing_ripple_hops(parse_sleep_layers_from_wave(wave_text))
        halt_reason, hold_nodes, failed_nodes, surprise_hold = await execute_layer_ripple(
            p_label,
            p_nodes,
            origins=origins,
            evaluated=evaluated,
            visited_sleep=visited_sleep,
            slug_eval_counts=slug_eval_counts,
            prior_layer_of_slug=prior_layer_of_slug,
            prior_commit_layer=prior_commit_layer,
            latest_commit_of_slug=latest_commit_of_slug,
            wave_deltas=wave_deltas,
            wave_no_deltas=wave_no_deltas,
            layers_summary=layers_summary,
            problems=problems,
            surprise_evaluations=surprise_evaluations,
            concurrency_override=concurrency_override,
            drafter_type=drafter_type,
            translator_type=translator_type,
            recap_type=recap_type,
            agent_model=agent_model,
            initial_hop=ripple_initial_hop,
            initial_consecutive_surprises=resume_consecutive_surprises,
            initial_last_surprise_log=resume_last_surprise_log,
            extended_hop_cue=extended_hop_cue,
            ignore_convergence_gate=ignore_convergence_gate,
        )
        wave_text = wave_path.read_text(encoding="utf-8")

    # Step 4: Post-Wave Cross-Link Sweep (_post-wave-sweep) with incremental r >= 2 S_post loop
    round_num = max_spost_round_in_wave(wave_text) + 1
    prev_sweep_head: str | None = None
    prev_round_deltas: list[str] = []
    while halt_reason is None and not is_wave_item_checked(wave_text, "_post-wave-sweep"):
        if (ROOT / "work" / "_wake" / "interrupt").exists() or not wave_matches_origins(origins, root=ROOT):
            halt_reason = "PAUSED_FOR_WAKE"
            break
        mismatches = check_charter_hashes(drafter_type, translator_type, recap_type, root=ROOT)
        if mismatches:
            halt_reason = f"CHARTER_CHANGED:{mismatches}"
            break

        phase(f"Post-wave cross-link sweep (round {round_num})")
        await run_cmd(["node", "scripts/project-posts-graph.mjs"], check=True)
        graph_maps = load_graph_maps(root=ROOT)

        post_dir = prepare_post_sweep_dir(round_num, root=ROOT)

        visited_sleep_sorted = sorted(visited_sleep)
        cat_proc = await run_cmd(
            ["node", "scripts/project-posts-graph.mjs", "--catalog", "--exclude", *visited_sleep_sorted],
            check=True,
        )
        (post_dir / "catalog.md").write_text(cat_proc.stdout, encoding="utf-8")

        incremental = round_num >= 2 and prev_sweep_head is not None and bool(prev_round_deltas)
        sweep_deltas = list(prev_round_deltas) if incremental else list(wave_deltas)
        iface_targets = (
            list(dict.fromkeys(prev_round_deltas))
            if incremental
            else list(dict.fromkeys(origin_slugs + wave_deltas))
        )
        iface_proc = await run_cmd(
            ["node", "scripts/project-posts-graph.mjs", "--interfaces", *iface_targets, "--exclude", *visited_sleep_sorted],
            check=True,
        )
        (post_dir / "interfaces.md").write_text(iface_proc.stdout, encoding="utf-8")

        diff_base = prev_sweep_head if incremental and prev_sweep_head else wave_base_sha
        diff_targets = compute_post_sweep_diff_targets(
            origin_slugs,
            wave_deltas,
            prev_round_deltas,
            incremental=incremental,
        )
        if diff_targets:
            diff_proc = await run_cmd(
                ["git", "diff", "-U0", diff_base, "HEAD", "--", *[f"content/posts/{s}.md" for s in diff_targets]],
                check=False,
            )
            moved_text = (
                diff_proc.stdout
                if diff_proc.returncode == 0 and diff_proc.stdout.strip()
                else f"# No post diffs between {diff_base} and HEAD\n"
            )
        else:
            moved_text = "# No DELTA post diffs in sweep scope\n"
        (post_dir / "moved.md").write_text(moved_text, encoding="utf-8")

        post_res = await agent(
            prompt=build_post_sweep_prompt(
                origins,
                sweep_deltas,
                latest_commit_of_slug,
                round_num=round_num,
                incremental=incremental,
                today=today,
            ),
            schema=SWEEP_SCHEMA,
            role=f"Drafter: _post-wave-sweep (r{round_num})",
            type_name=drafter_type,
            workspace="inherit",
            model=agent_model,
        )
        if post_res["status"] == "HOLD" or post_res["verdict"] == "HOLD":
            upsert_wave_checkbox(sleep_section_prefix, "_post-wave-sweep", "HOLD — awaiting Operator", root=ROOT)
            halt_reason = "HOLD"
            hold_nodes.append({"slug": "_post-wave-sweep", "note": post_res.get("note", "")})
            break
        if post_res["status"] == "FAIL":
            halt_reason = "NODE_FAILURE"
            failed_nodes.append({"slug": "_post-wave-sweep", "error": post_res.get("note", "Post-wave sweep FAIL")})
            break

        ok_post, v_post, _, err_post = await verify_stage1_sweep("_post-wave-sweep", post_res["sha256"])
        if not ok_post:
            problems.append(f"_post-wave-sweep (r{round_num}): Stage 1 ({summarize_gate_error(err_post)})")
            post_res = await agent(
                prompt=build_post_sweep_prompt(
                    origins,
                    sweep_deltas,
                    latest_commit_of_slug,
                    round_num=round_num,
                    incremental=incremental,
                    today=today,
                    repair_error=err_post,
                ),
                schema=SWEEP_SCHEMA,
                role=f"Drafter Repair: _post-wave-sweep (r{round_num})",
                type_name=drafter_type,
                workspace="inherit",
                model=agent_model,
            )
            if post_res["status"] == "HOLD" or post_res["verdict"] == "HOLD":
                upsert_wave_checkbox(sleep_section_prefix, "_post-wave-sweep", "HOLD — awaiting Operator", root=ROOT)
                halt_reason = "HOLD"
                hold_nodes.append({"slug": "_post-wave-sweep", "note": post_res.get("note", "")})
                break
            ok_post, v_post, _, err_post = await verify_stage1_sweep("_post-wave-sweep", post_res["sha256"])
            if not ok_post:
                halt_reason = "NODE_FAILURE"
                failed_nodes.append({"slug": "_post-wave-sweep", "error": err_post})
                break

        s_post_nodes: list[dict] = []
        if v_post != "NO_DELTA":
            seen_sp: set[str] = set()
            for cand in post_res.get("candidates") or []:
                c_slug = str(cand.get("slug", "")).strip()
                if not c_slug or c_slug in visited_sleep or c_slug not in graph_maps["all_posts"] or c_slug in seen_sp:
                    continue
                seen_sp.add(c_slug)
                c_priors = await resolve_sweep_prior_tokens(
                    cand.get("priors"),
                    latest_commit_of_slug,
                    graph_maps["all_posts"],
                    origin_tokens,
                    root=ROOT,
                )
                c_reason = str(cand.get("reason") or "").strip()
                node_entry: dict = {"slug": c_slug, "priors": c_priors}
                if c_reason:
                    node_entry["sweep_reason"] = c_reason
                s_post_nodes.append(node_entry)

        if not s_post_nodes:
            upsert_wave_checkbox(sleep_section_prefix, "_post-wave-sweep", "x", " (NO_DELTA; `S_post = ∅`)", root=ROOT)
            log(f"_post-wave-sweep (r{round_num}): NO_DELTA (S_post = ∅)")
            break

        sp_label = "S_post" if round_num == 1 else f"S_post r{round_num}"
        s_post_nodes.sort(key=lambda n: (-graph_maps["out_degree"].get(n["slug"], 0), n["slug"]))
        save_sweep_reasons(
            sp_label,
            {n["slug"]: n["sweep_reason"] for n in s_post_nodes if n.get("sweep_reason")},
            root=ROOT,
        )
        append_layer_section(sp_label, s_post_nodes, root=ROOT)
        for n in s_post_nodes:
            visited_sleep.add(n["slug"])
            for p_tok in n["priors"]:
                evaluated.add((n["slug"], p_tok))
        union_visited_in_wave([n["slug"] for n in s_post_nodes], root=ROOT)

        head_proc = await run_cmd(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, check=True)
        prev_sweep_head = head_proc.stdout.strip().lower()
        round_deltas: list[str] = []

        halt_reason, sp_holds, sp_fails, sp_surprise_hold = await execute_layer_ripple(
            sp_label,
            s_post_nodes,
            origins=origins,
            evaluated=evaluated,
            visited_sleep=visited_sleep,
            slug_eval_counts=slug_eval_counts,
            prior_layer_of_slug=prior_layer_of_slug,
            prior_commit_layer=prior_commit_layer,
            latest_commit_of_slug=latest_commit_of_slug,
            wave_deltas=wave_deltas,
            wave_no_deltas=wave_no_deltas,
            layers_summary=layers_summary,
            problems=problems,
            surprise_evaluations=surprise_evaluations,
            concurrency_override=concurrency_override,
            drafter_type=drafter_type,
            translator_type=translator_type,
            recap_type=recap_type,
            agent_model=agent_model,
            initial_hop=1,
            extended_hop_cue=extended_hop_cue,
            ignore_convergence_gate=ignore_convergence_gate,
            round_deltas=round_deltas,
        )
        hold_nodes.extend(sp_holds)
        failed_nodes.extend(sp_fails)
        if sp_surprise_hold is not None:
            surprise_hold = sp_surprise_hold
        wave_text = wave_path.read_text(encoding="utf-8")
        if halt_reason is None and not round_deltas:
            upsert_wave_checkbox(
                sleep_section_prefix,
                "_post-wave-sweep",
                "x",
                f" (NO_DELTA; `S_post = ∅` — zero new DELTA commits from `{sp_label}`)",
                root=ROOT,
            )
            log(f"_post-wave-sweep: stopping after {sp_label} (zero new DELTA commits)")
            break
        prev_round_deltas = round_deltas
        round_num += 1

    # Step 4.5: Conditional Sleep Book Sync for flagged `_book:<name>` todo items (strictly after `_post-wave-sweep`)
    book_sync_summary: dict | None = None
    if halt_reason is None and is_wave_item_checked(wave_path.read_text(encoding="utf-8"), "_post-wave-sweep"):
        bs_halt, book_sync_summary, bs_holds, bs_fails = await run_sleep_book_sync(
            origins,
            drafter_type=drafter_type,
            translator_type=translator_type,
            agent_model=agent_model,
            problems=problems,
        )
        hold_nodes.extend(bs_holds)
        failed_nodes.extend(bs_fails)
        if bs_halt is not None:
            halt_reason = bs_halt

    # Step 5: Conditional Recap on confirmed problems/repairs; preserve workspaces on zero-fault completion
    open_issues = 0
    recap_log: str | None = None
    protected_outer_anchors: list[str] = []
    guard_note: str | None = None
    quota_exhausted = halt_reason == "QUOTA_EXHAUSTED"
    if problems and halt_reason not in ("SURPRISE_HOLD", "QUOTA_EXHAUSTED"):
        open_issues, protected_outer_anchors, recap_log, guard_note, quota_exhausted = await run_conditional_sleep_recap(
            primary_origin,
            problems,
            recap_type=recap_type,
            agent_model=agent_model,
        )

    stop_reason = (
        "QUOTA_EXHAUSTED" if quota_exhausted
        else "SURPRISE_HOLD" if halt_reason == "SURPRISE_HOLD"
        else "OPEN_ISSUES" if (protected_outer_anchors or open_issues > 0)
        else halt_reason if halt_reason is not None
        else "DONE"
    )
    if stop_reason == "DONE":
        has_deep_sleep_tail = "## Deep Sleep Batch" in wave_path.read_text(encoding="utf-8")
        tail_note = " (paused /deep-sleep tail preserved)" if has_deep_sleep_tail else ""
        update_wave_status(f"/sleep complete — ready for /deep-sleep{tail_note}", root=ROOT)
    elif stop_reason == "SURPRISE_HOLD" and wave_matches_origins(origins, root=ROOT):
        prop_layer = surprise_hold.get("proposed_layer", "next layer") if surprise_hold else "next layer"
        update_wave_status(f"/sleep paused (SURPRISE_HOLD before {prop_layer})", root=ROOT)
    elif wave_matches_origins(origins, root=ROOT):
        update_wave_status(f"/sleep paused ({stop_reason})", root=ROOT)

    return {
        "stop_reason": stop_reason,
        "origins": origin_tokens,
        "refreshed_origins": refreshed_origins,
        "layers_run": len(layers_summary),
        "layers": layers_summary,
        "book_sync": book_sync_summary,
        "delta_slugs": wave_deltas,
        "no_delta_slugs": wave_no_deltas,
        "hold_nodes": hold_nodes,
        "failed_nodes": failed_nodes,
        "surprise_hold": surprise_hold,
        "surprise_evaluations": surprise_evaluations,
        "problems": problems,
        "open_issues": open_issues,
        "recap_log": recap_log,
        "protected_outer_anchors": protected_outer_anchors,
        "guard_note": guard_note,
    }


result = await main()
print(json.dumps(result, indent=2))
