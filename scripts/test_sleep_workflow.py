#!/usr/bin/env python3
"""Unit tests for `scripts/sleep-workflow.py` convergence surprise evaluation,
Wave Origin anchoring, and `work/carry-over.md` retirement."""

from __future__ import annotations

import ast
import asyncio
from pathlib import Path
import subprocess
import tempfile
import types
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATH = REPO_ROOT / "scripts" / "sleep-workflow.py"


def load_workflow_module() -> types.ModuleType:
    """Compile and exec `scripts/sleep-workflow.py` without running its top-level `await main()`."""
    src = WORKFLOW_PATH.read_text(encoding="utf-8")
    marker = "\nresult = await main()\n"
    if marker not in src:
        raise AssertionError("Expected trailing `result = await main()` entrypoint in sleep-workflow.py")
    body = src.split(marker, 1)[0]
    # Syntax-verify full workflow script verbatim (including top-level await as Antigravity runs it)
    compile(src, str(WORKFLOW_PATH), "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)

    mod = types.ModuleType("sleep_workflow_under_test")
    mod.__file__ = str(WORKFLOW_PATH)
    exec(compile(body, str(WORKFLOW_PATH), "exec"), mod.__dict__)
    return mod


SW = load_workflow_module()


class TestSleepWorkflowConvergenceSurprise(unittest.TestCase):
    def test_count_trailing_ripple_hops_resets_at_spost(self) -> None:
        self.assertEqual(SW.count_trailing_ripple_hops([{"label": "L1"}]), 1)
        self.assertEqual(SW.count_trailing_ripple_hops([{"label": "L1"}, {"label": "L2"}]), 2)
        self.assertEqual(
            SW.count_trailing_ripple_hops(
                [{"label": "L1"}, {"label": "L2"}, {"label": "S_post"}, {"label": "L3"}]
            ),
            2,
        )
        self.assertEqual(
            SW.count_trailing_ripple_hops(
                [{"label": "L1"}, {"label": "S_post"}, {"label": "L2"}, {"label": "S_post r2"}]
            ),
            1,
        )

    def test_detect_convergence_surprise_clean_damping(self) -> None:
        # Healthy 2026-12-26 L1(21) -> L2(4) damps cleanly with zero surprise cues
        next_nodes = [{"slug": f"post-{i}", "priors": ["hub@aaaa1111"]} for i in range(4)]
        res = SW.detect_convergence_surprise(
            next_nodes,
            cur_label="L1",
            cur_node_count=21,
            next_label="L2",
            next_hop=2,
            origin_slugs=["origin-post"],
            slug_eval_counts={"hub": 1},
        )
        self.assertIsNone(res)

    def test_detect_convergence_surprise_small_layer_not_noisy(self) -> None:
        # Tiny 1 -> 3 ripple stays below SURPRISE_NON_DAMPING_MIN_NODES
        next_nodes = [{"slug": f"p-{i}", "priors": ["a@11111111"]} for i in range(3)]
        res = SW.detect_convergence_surprise(
            next_nodes,
            cur_label="S_post",
            cur_node_count=1,
            next_label="L2",
            next_hop=2,
            origin_slugs=["origin-post"],
            slug_eval_counts={"a": 1},
        )
        self.assertIsNone(res)

    def test_detect_convergence_surprise_hub_jump_and_post525_l4(self) -> None:
        # 2026-12-26 S_post(7) -> L4(22): fires non_damping_frontier cue for cold evaluation
        hub_nodes = [{"slug": f"new-{i}", "priors": ["p@bbbb2222"]} for i in range(22)]
        res_hub = SW.detect_convergence_surprise(
            hub_nodes,
            cur_label="S_post",
            cur_node_count=7,
            next_label="L4",
            next_hop=2,
            origin_slugs=["origin-post"],
            slug_eval_counts={"p": 1},
        )
        self.assertIsNotNone(res_hub)
        self.assertTrue(any(c.startswith("non_damping_frontier(") for c in res_hub["cues"]))

        # Post #525 L3(15) -> L4(20) with 12 re-evals and 1 slug queued for 3rd eval: fires 4 cues
        counts = {f"re-{i}": 1 for i in range(11)}
        counts["symptom-and-cause"] = 2
        l4_nodes = [{"slug": "symptom-and-cause", "priors": ["w@2ea10116"]}] + [
            {"slug": f"re-{i}", "priors": ["w@2ea10116"]} for i in range(11)
        ] + [{"slug": f"fresh-{i}", "priors": ["w@2ea10116"]} for i in range(8)]
        res_l4 = SW.detect_convergence_surprise(
            l4_nodes,
            cur_label="L3",
            cur_node_count=15,
            next_label="L4",
            next_hop=4,
            origin_slugs=["post-525"],
            slug_eval_counts=counts,
        )
        self.assertIsNotNone(res_l4)
        joined = " | ".join(res_l4["cues"])
        self.assertIn("non_damping_frontier(", joined)
        self.assertIn("slug_cycling(", joined)
        self.assertIn("re_eval_ratio(", joined)
        self.assertIn("extended_chain_depth(", joined)
        self.assertEqual(res_l4["cycling_slugs"], {"symptom-and-cause": 3})

    def test_detect_convergence_surprise_origin_reentry(self) -> None:
        res = SW.detect_convergence_surprise(
            [{"slug": "post-525", "priors": ["zi-you@484ebea8"]}],
            cur_label="L5",
            cur_node_count=28,
            next_label="L6",
            next_hop=2,
            origin_slugs=["post-525"],
            slug_eval_counts={"zi-you": 1},
        )
        self.assertIsNotNone(res)
        self.assertEqual(res["origin_reentry"], ["post-525"])
        self.assertTrue(any(c.startswith("origin_reentry(") for c in res["cues"]))

    def test_retire_carry_over_and_drafter_prompt_scoping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            work.mkdir()
            co = work / "carry-over.md"
            co.write_text("# Carry-Over\n- Prior: test\n", encoding="utf-8")

            old_root = SW.ROOT
            try:
                SW.ROOT = root
                origins = [("origin-post", "04934586")]
                p_l1 = SW.build_sleep_drafter_prompt(
                    {"slug": "target-a", "priors": ["origin-post@04934586"]},
                    layer_label="L1",
                    today="2026-12-29",
                    origins=origins,
                )
                self.assertIn("`work/carry-over.md`", p_l1)
                self.assertNotIn("Wave Origin Anchor", p_l1)

                p_l2 = SW.build_sleep_drafter_prompt(
                    {"slug": "target-b", "priors": ["target-a@75e961c2"]},
                    layer_label="L2",
                    today="2026-12-29",
                    origins=origins,
                )
                self.assertNotIn("work/carry-over.md", p_l2)
                self.assertIn("Wave Origin Anchor (`N`): `origin-post@04934586`", p_l2)

                self.assertTrue(SW.retire_carry_over_after_l1(root=root))
                self.assertFalse(co.exists())
                self.assertTrue((work / "_plan-consolidation" / "carry-over-consumed.md").is_file())
                self.assertFalse(SW.retire_carry_over_after_l1(root=root))
            finally:
                SW.ROOT = old_root

    def test_evaluate_convergence_surprise_proceed_hold_readonly_and_consecutive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
            (root / "content" / "posts").mkdir(parents=True)
            (root / "content" / "posts" / "p1.md").write_text("# P1\n\nBody.\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=root, check=True)

            surprise = {
                "cur_label": "L3",
                "cur_node_count": 15,
                "proposed_layer": "L4",
                "proposed_node_count": 20,
                "next_hop": 4,
                "cues": ["non_damping_frontier(hop=4, L3=15->L4=20)"],
                "origin_reentry": [],
                "re_eval_count": 12,
                "re_eval_ratio": 0.60,
                "cycling_slugs": {"symptom": 3},
                "proposed_preview": [{"slug": "symptom", "priors": ["p1@12345678"]}],
            }
            parents = [{"slug": "p1", "commit_sha": "", "restater_slugs": ["symptom"], "propagates_core": False}]

            captured_prompts: list[str] = []

            async def mock_agent_proceed(**kwargs):
                captured_prompts.append(kwargs["prompt"])
                return {
                    "verdict": "PROCEED",
                    "log": "work/_logs/sleep-origin-surprise-l4.md",
                    "summary": "Genuine hub fan-out anchored to N.",
                    "drift_origin": "none",
                }

            SW.agent = mock_agent_proceed
            v1, d1 = asyncio.run(
                SW.evaluate_convergence_surprise(
                    "origin",
                    [("origin", "04934586")],
                    surprise,
                    parents,
                    [],
                    cur_label="L3",
                    consecutive_surprises=0,
                    last_surprise_log=None,
                    recap_type="recap-test",
                    agent_model="inherit",
                    root=root,
                )
            )
            self.assertEqual(v1, "PROCEED")
            self.assertEqual(d1["reason"], "evaluated_proceed")
            self.assertTrue((root / d1["input_log"]).is_file())
            # Ensure prompt interpolated all placeholders cleanly
            self.assertNotIn("{cur_label}", captured_prompts[0])
            self.assertNotIn("{next_label}", captured_prompts[0])
            self.assertNotIn("{input_log_rel}", captured_prompts[0])
            self.assertIn("`L3`", captured_prompts[0])
            self.assertIn("`L4`", captured_prompts[0])

            # 2nd consecutive unresolved surprise escalates WITHOUT calling agent()
            called_again = False

            async def mock_agent_should_not_run(**kwargs):
                nonlocal called_again
                called_again = True
                return {"verdict": "PROCEED", "log": "x", "summary": "x"}

            SW.agent = mock_agent_should_not_run
            v2, d2 = asyncio.run(
                SW.evaluate_convergence_surprise(
                    "origin",
                    [("origin", "04934586")],
                    {**surprise, "proposed_layer": "L5", "next_hop": 5},
                    parents,
                    [],
                    cur_label="L4",
                    consecutive_surprises=1,
                    last_surprise_log=d1["log"],
                    recap_type="recap-test",
                    agent_model="inherit",
                    root=root,
                )
            )
            self.assertFalse(called_again)
            self.assertEqual(v2, "HOLD")
            self.assertEqual(d2["reason"], "consecutive_unresolved_surprise")
            self.assertTrue((root / d2["log"]).is_file())

            # Read-only tracked-file guard forces HOLD if evaluator touches a tracked file
            async def mock_agent_mutates_tracked(**kwargs):
                (root / "content" / "posts" / "p1.md").write_text("# P1\n\nMutated!\n", encoding="utf-8")
                return {
                    "verdict": "PROCEED",
                    "log": "work/_logs/sleep-origin-surprise-l4.md",
                    "summary": "Claimed proceed.",
                }

            SW.agent = mock_agent_mutates_tracked
            v3, d3 = asyncio.run(
                SW.evaluate_convergence_surprise(
                    "origin",
                    [("origin", "04934586")],
                    surprise,
                    parents,
                    [],
                    cur_label="L3",
                    consecutive_surprises=0,
                    last_surprise_log=None,
                    recap_type="recap-test",
                    agent_model="inherit",
                    root=root,
                )
            )
            self.assertEqual(v3, "HOLD")
            self.assertEqual(d3["unexpected_dirty"], ["content/posts/p1.md"])

    def test_post_sweep_diff_targets_includes_midwave_origin_refinements(self) -> None:
        # Round 1 includes origin_slugs + wave_deltas (deduplicated), even if wave_deltas is empty
        self.assertEqual(
            SW.compute_post_sweep_diff_targets(["origin-n"], ["delta-a", "origin-n", "delta-b"], [], incremental=False),
            ["origin-n", "delta-a", "delta-b"],
        )
        self.assertEqual(
            SW.compute_post_sweep_diff_targets(["origin-n"], [], [], incremental=False),
            ["origin-n"],
        )
        # Incremental round r >= 2 stays strictly scoped to prev_round_deltas
        self.assertEqual(
            SW.compute_post_sweep_diff_targets(["origin-n"], ["delta-a"], ["sp-1", "sp-2"], incremental=True),
            ["sp-1", "sp-2"],
        )

        # End-to-end git diff check: untouched origin emits zero hunks; refined origin emits its hunk
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
            posts = root / "content" / "posts"
            posts.mkdir(parents=True)
            (posts / "origin-n.md").write_text("# Origin\n\nOld origin sentence.\n", encoding="utf-8")
            (posts / "delta-a.md").write_text("# Delta A\n\nOld A.\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "base"], cwd=root, check=True)
            base_sha = subprocess.run(
                ["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True, check=True
            ).stdout.strip()

            (posts / "delta-a.md").write_text("# Delta A\n\nNew A.\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "l1"], cwd=root, check=True)

            targets = SW.compute_post_sweep_diff_targets(["origin-n"], ["delta-a"], [], incremental=False)
            diff1 = subprocess.run(
                ["git", "diff", "-U0", base_sha, "HEAD", "--", *[f"content/posts/{s}.md" for s in targets]],
                cwd=root,
                capture_output=True,
                text=True,
                check=True,
            ).stdout
            self.assertIn("content/posts/delta-a.md", diff1)
            self.assertNotIn("content/posts/origin-n.md", diff1)

            # Mid-wave origin refinement (e.g., SURPRISE_HOLD Option 2)
            (posts / "origin-n.md").write_text("# Origin\n\nRefined origin sentence.\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "option2"], cwd=root, check=True)

            diff2 = subprocess.run(
                ["git", "diff", "-U0", base_sha, "HEAD", "--", *[f"content/posts/{s}.md" for s in targets]],
                cwd=root,
                capture_output=True,
                text=True,
                check=True,
            ).stdout
            self.assertIn("content/posts/delta-a.md", diff2)
            self.assertIn("content/posts/origin-n.md", diff2)
            self.assertIn("+Refined origin sentence.", diff2)

    def test_execute_layer_ripple_resume_full_layer_count_and_consecutive_surprise(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "charters").mkdir(parents=True)
            for role in ("drafter", "translator", "recap"):
                (root / "docs" / "charters" / f"{role}.md").write_text(f"# {role}\n", encoding="utf-8")
            types_map = {
                role: f"{role}-{SW.sha256_file(root / 'docs' / 'charters' / f'{role}.md')[:8]}"
                for role in ("drafter", "translator", "recap")
            }

            (root / "work").mkdir(parents=True)
            l1_items = [
                f"- [x] `l1-done-{i}` (Prior: `origin-n@aaaa1111`) (NO_DELTA)"
                for i in range(18)
            ] + ["- [ ] `l1-last` (Prior: `origin-n@aaaa1111`)"]
            (root / "work" / "wave.md").write_text(
                "# Sleep Consolidation Wave\n\n"
                "- N: origin-n@aaaa1111\n"
                "- Status: /sleep in progress\n\n"
                "## L1 (19)\n"
                + "\n".join(l1_items)
                + "\n\n## Visited (20)\n- `origin-n`\n",
                encoding="utf-8",
            )

            next_six = [f"l2-{i}" for i in range(6)]
            graph_data = {
                "nodes": [
                    {"kind": "post", "slug": s, "out_degree": 1, "in_degree": 1, "links_out": []}
                    for s in (["origin-n", "l1-last"] + next_six)
                ],
                "edges": [],
            }
            (root / "docs" / "posts.graph.json").write_text(SW.json.dumps(graph_data), encoding="utf-8")

            # Capture detect_convergence_surprise calls and avoid real subprocess/LLM calls
            seen_cur_counts: list[int] = []
            orig_detect = SW.detect_convergence_surprise
            orig_root = SW.ROOT
            orig_parallel = getattr(SW, "parallel", None)
            orig_phase = getattr(SW, "phase", None)
            orig_log = getattr(SW, "log", None)
            orig_safe_run = SW.safe_run_sleep_node
            orig_stage3 = SW.run_layer_stage3
            orig_run_cmd = SW.run_cmd
            orig_agent = getattr(SW, "agent", None)

            def spy_detect(next_nodes, **kwargs):
                seen_cur_counts.append(kwargs["cur_node_count"])
                return orig_detect(next_nodes, **kwargs)

            async def fake_parallel(items, fn):
                return [await fn(it) for it in items]

            async def fake_run_cmd(cmd, **kwargs):
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            async def fake_safe_run(node, sem, **kwargs):
                if node["slug"] == "l1-last":
                    return {
                        "slug": "l1-last",
                        "state": "DONE",
                        "verdict": "DELTA (propagates)",
                        "priors": ["origin-n@aaaa1111"],
                        "restater_slugs": next_six,
                        "restater_entries": [{"slug": s, "loc": f"{s}:1", "lines": [1], "is_new_claim": False} for s in next_six],
                        "repairs": 0,
                        "repair_notes": [],
                    }
                return {"slug": node["slug"], "state": "DONE", "verdict": "NO_DELTA", "restater_slugs": [], "repairs": 0, "repair_notes": []}

            async def fake_stage3(layer_label, origins, completed_nodes, hold_nodes, failed_nodes):
                delta_nodes = [r for r in completed_nodes if r["verdict"] != "NO_DELTA"]
                return {
                    "layer": layer_label,
                    "delta_slugs": [r["slug"] for r in delta_nodes],
                    "no_delta_slugs": [r["slug"] for r in completed_nodes if r["verdict"] == "NO_DELTA"],
                    "propagating": [
                        {
                            "slug": r["slug"],
                            "commit_sha": "bbbb2222",
                            "priors": r.get("priors", []),
                            "restater_slugs": r.get("restater_slugs", []),
                            "restater_entries": r.get("restater_entries"),
                            "propagates_core": False,
                        }
                        for r in delta_nodes
                    ],
                    "commit": "bbbb2222" if delta_nodes else "none",
                    "deploy_run": None,
                    "problems": [],
                }

            agent_calls = 0

            async def fake_agent(**kwargs):
                nonlocal agent_calls
                agent_calls += 1
                return {"verdict": "PROCEED", "log": "work/_logs/x.md", "summary": "ok"}

            try:
                SW.ROOT = root
                SW.detect_convergence_surprise = spy_detect
                SW.parallel = fake_parallel
                SW.phase = lambda msg: None
                SW.log = lambda msg: None
                SW.safe_run_sleep_node = fake_safe_run
                SW.run_layer_stage3 = fake_stage3
                SW.run_cmd = fake_run_cmd
                SW.agent = fake_agent

                # Case 1: Mid-layer resume of 1 remaining node in 19-node L1 -> 6 nodes in L2
                # Must pass cur_node_count=19 (not 1), so 19 -> 6 damps cleanly with ZERO surprises!
                ev_list: list[dict] = []
                halt, _, _, shold = asyncio.run(
                    SW.execute_layer_ripple(
                        "L1",
                        [{"slug": "l1-last", "priors": ["origin-n@aaaa1111"]}],
                        origins=[("origin-n", "aaaa1111")],
                        evaluated={("l1-last", "origin-n@aaaa1111")},
                        visited_sleep={"origin-n", "l1-last"},
                        slug_eval_counts={},
                        prior_layer_of_slug={},
                        prior_commit_layer={},
                        latest_commit_of_slug={"origin-n": "aaaa1111"},
                        wave_deltas=[],
                        wave_no_deltas=[],
                        layers_summary=[],
                        problems=[],
                        surprise_evaluations=ev_list,
                        concurrency_override=2,
                        drafter_type=types_map["drafter"],
                        translator_type=types_map["translator"],
                        recap_type=types_map["recap"],
                        agent_model="inherit",
                        initial_hop=1,
                    )
                )
                self.assertIsNone(halt)
                self.assertIsNone(shold)
                self.assertEqual(seen_cur_counts, [19])
                self.assertEqual(ev_list, [])
                self.assertEqual(agent_calls, 0)

                # Case 2: Resume carrying initial_consecutive_surprises=1 escalates directly to SURPRISE_HOLD
                # on a 2nd consecutive surprise (here hop=4 extended_chain_depth) without calling agent()
                ev_list2: list[dict] = []
                halt2, _, _, shold2 = asyncio.run(
                    SW.execute_layer_ripple(
                        "L3",
                        [{"slug": "l1-last", "priors": ["origin-n@aaaa1111"]}],
                        origins=[("origin-n", "aaaa1111")],
                        evaluated=set(),
                        visited_sleep={"origin-n", "l1-last"},
                        slug_eval_counts={},
                        prior_layer_of_slug={},
                        prior_commit_layer={},
                        latest_commit_of_slug={"origin-n": "aaaa1111"},
                        wave_deltas=[],
                        wave_no_deltas=[],
                        layers_summary=[],
                        problems=[],
                        surprise_evaluations=ev_list2,
                        concurrency_override=2,
                        drafter_type=types_map["drafter"],
                        translator_type=types_map["translator"],
                        recap_type=types_map["recap"],
                        agent_model="inherit",
                        initial_hop=3,
                        initial_consecutive_surprises=1,
                        initial_last_surprise_log="work/_logs/sleep-origin-n-surprise-l3.md",
                    )
                )
                self.assertEqual(halt2, "SURPRISE_HOLD")
                self.assertIsNotNone(shold2)
                self.assertEqual(shold2["reason"], "consecutive_unresolved_surprise")
                self.assertEqual(shold2["previous_surprise_log"], "work/_logs/sleep-origin-n-surprise-l3.md")
                self.assertEqual(agent_calls, 0)
            finally:
                SW.ROOT = orig_root
                SW.detect_convergence_surprise = orig_detect
                if orig_parallel is not None:
                    SW.parallel = orig_parallel
                if orig_phase is not None:
                    SW.phase = orig_phase
                if orig_log is not None:
                    SW.log = orig_log
                SW.safe_run_sleep_node = orig_safe_run
                SW.run_layer_stage3 = orig_stage3
                SW.run_cmd = orig_run_cmd
                if orig_agent is not None:
                    SW.agent = orig_agent

    def test_sweep_reasons_persist_across_l1_and_spost_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "work").mkdir(parents=True)
            (root / "work" / "wave.md").write_text(
                "# Sleep Consolidation Wave\n\n"
                "- N: origin-n@d2a02590\n"
                "- Status: /sleep in progress\n\n"
                "## Sleep Wave (`origin-n@d2a02590`)\n"
                "- [x] `_plan-consolidation` (NO_DELTA)\n"
                "- [x] `_reverse-link-sweep` (DELTA; `S_pre = s-pre-node`)\n\n"
                "## Visited (3)\n"
                "- `origin-n`\n"
                "- `direct-link-node`\n"
                "- `s-pre-node`\n",
                encoding="utf-8",
            )

            l1_nodes = [
                {"slug": "direct-link-node", "priors": ["origin-n@d2a02590"]},
                {
                    "slug": "s-pre-node",
                    "priors": ["origin-n@d2a02590"],
                    "sweep_reason": "s-pre-node:41,43 contradicts origin-n:19,21",
                },
            ]
            SW.save_sweep_reasons(
                "L1",
                {"s-pre-node": "s-pre-node:41,43 contradicts origin-n:19,21"},
                root=root,
            )
            SW.append_layer_section("L1", l1_nodes, root=root)

            layers = SW.parse_sleep_layers_from_wave((root / "work" / "wave.md").read_text(encoding="utf-8"))
            rebuilt = SW.build_pending_layer_nodes(layers[0], ["origin-n@d2a02590"], root=root)
            by_slug = {n["slug"]: n for n in rebuilt}
            self.assertNotIn("sweep_reason", by_slug["direct-link-node"])
            self.assertEqual(
                by_slug["s-pre-node"]["sweep_reason"],
                "s-pre-node:41,43 contradicts origin-n:19,21",
            )

            old_root = SW.ROOT
            try:
                SW.ROOT = root
                prompt_spre = SW.build_sleep_drafter_prompt(
                    by_slug["s-pre-node"],
                    layer_label="L1",
                    today="2026-12-29",
                    origins=[("origin-n", "d2a02590")],
                )
                prompt_direct = SW.build_sleep_drafter_prompt(
                    by_slug["direct-link-node"],
                    layer_label="L1",
                    today="2026-12-29",
                    origins=[("origin-n", "d2a02590")],
                )
            finally:
                SW.ROOT = old_root

            self.assertIn(
                "- Sweep trigger locator/reason: s-pre-node:41,43 contradicts origin-n:19,21",
                prompt_spre,
            )
            self.assertNotIn("Sweep trigger locator/reason", prompt_direct)

            # S_post round 1 -> archived to _post-wave-sweep-r1 -> round 2 S_post r2: zero cross-round bleed
            SW.save_sweep_reasons("S_post", {"sp-1": "sp-1:25,27 restates moved claim"}, root=root)
            self.assertEqual(
                SW.load_sweep_reasons("S_post", root=root),
                {"sp-1": "sp-1:25,27 restates moved claim"},
            )
            self.assertEqual(SW.load_sweep_reasons("S_post r2", root=root), {})
            (root / "work" / "_post-wave-sweep").rename(root / "work" / "_post-wave-sweep-r1")
            SW.save_sweep_reasons("S_post r2", {"sp-2": "sp-2:9,11 restates r1 moved claim"}, root=root)
            self.assertEqual(
                SW.load_sweep_reasons("S_post", root=root),
                {"sp-1": "sp-1:25,27 restates moved claim"},
            )
            self.assertEqual(
                SW.load_sweep_reasons("S_post r2", root=root),
                {"sp-2": "sp-2:9,11 restates r1 moved claim"},
            )
            self.assertEqual(SW.load_sweep_reasons("L2", root=root), {})

    def test_record_wave_outcome_keeps_top_level_delta_and_no_delta_disjoint(self) -> None:
        # Unit transitions: NO_DELTA -> DELTA promotes cleanly; DELTA -> NO_DELTA stays in wave_deltas only
        deltas: list[str] = []
        no_deltas: list[str] = []
        SW.record_wave_outcome("post-a", is_delta=False, wave_deltas=deltas, wave_no_deltas=no_deltas)
        SW.record_wave_outcome("post-b", is_delta=True, wave_deltas=deltas, wave_no_deltas=no_deltas)
        self.assertEqual(deltas, ["post-b"])
        self.assertEqual(no_deltas, ["post-a"])

        SW.record_wave_outcome("post-a", is_delta=True, wave_deltas=deltas, wave_no_deltas=no_deltas)
        SW.record_wave_outcome("post-b", is_delta=False, wave_deltas=deltas, wave_no_deltas=no_deltas)
        self.assertEqual(deltas, ["post-b", "post-a"])
        self.assertEqual(no_deltas, [])

        # End-to-end through execute_layer_ripple: L1 (post-a NO_DELTA, post-p DELTA propagates->post-a) -> L2 (post-a DELTA)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "charters").mkdir(parents=True)
            for role in ("drafter", "translator", "recap"):
                (root / "docs" / "charters" / f"{role}.md").write_text(f"# {role}\n", encoding="utf-8")
            types_map = {
                role: f"{role}-{SW.sha256_file(root / 'docs' / 'charters' / f'{role}.md')[:8]}"
                for role in ("drafter", "translator", "recap")
            }
            (root / "work").mkdir(parents=True)
            (root / "work" / "wave.md").write_text(
                "# Sleep Consolidation Wave\n\n"
                "- N: origin-n@aaaa1111\n"
                "- Status: /sleep in progress\n\n"
                "## L1 (2)\n"
                "- [ ] `post-a` (Prior: `origin-n@aaaa1111`)\n"
                "- [ ] `post-p` (Prior: `origin-n@aaaa1111`)\n\n"
                "## Visited (3)\n"
                "- `origin-n`\n"
                "- `post-a`\n"
                "- `post-p`\n",
                encoding="utf-8",
            )
            graph_data = {
                "nodes": [
                    {"kind": "post", "slug": s, "out_degree": 1, "in_degree": 1, "links_out": []}
                    for s in ("origin-n", "post-a", "post-p")
                ],
                "edges": [],
            }
            (root / "docs" / "posts.graph.json").write_text(SW.json.dumps(graph_data), encoding="utf-8")

            orig_root = SW.ROOT
            orig_parallel = getattr(SW, "parallel", None)
            orig_phase = getattr(SW, "phase", None)
            orig_log = getattr(SW, "log", None)
            orig_safe_run = SW.safe_run_sleep_node
            orig_stage3 = SW.run_layer_stage3
            orig_run_cmd = SW.run_cmd

            async def fake_parallel(items, fn):
                return [await fn(it) for it in items]

            async def fake_run_cmd(cmd, **kwargs):
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            async def fake_safe_run(node, sem, **kwargs):
                layer_label = kwargs["layer_label"]
                slug = node["slug"]
                if layer_label == "L1" and slug == "post-p":
                    return {
                        "slug": "post-p",
                        "state": "DONE",
                        "verdict": "DELTA (propagates)",
                        "priors": ["origin-n@aaaa1111"],
                        "restater_slugs": ["post-a"],
                        "restater_entries": [{"slug": "post-a", "loc": "post-a:41,43", "lines": [41, 43], "is_new_claim": False}],
                        "repairs": 0,
                        "repair_notes": [],
                    }
                if layer_label == "L2" and slug == "post-a":
                    return {
                        "slug": "post-a",
                        "state": "DONE",
                        "verdict": "DELTA (terminal)",
                        "priors": ["post-p@bbbb2222"],
                        "restater_slugs": [],
                        "repairs": 0,
                        "repair_notes": [],
                    }
                return {
                    "slug": slug,
                    "state": "DONE",
                    "verdict": "NO_DELTA",
                    "priors": node.get("priors", []),
                    "restater_slugs": [],
                    "repairs": 0,
                    "repair_notes": [],
                }

            async def fake_stage3(layer_label, origins, completed_nodes, hold_nodes, failed_nodes):
                delta_nodes = [r for r in completed_nodes if r["verdict"] != "NO_DELTA"]
                no_delta_nodes = [r for r in completed_nodes if r["verdict"] == "NO_DELTA"]
                sha = "bbbb2222" if layer_label == "L1" else "cccc3333"
                return {
                    "layer": layer_label,
                    "delta_slugs": [r["slug"] for r in delta_nodes],
                    "no_delta_slugs": [r["slug"] for r in no_delta_nodes],
                    "propagating": [
                        {
                            "slug": r["slug"],
                            "commit_sha": sha,
                            "priors": r.get("priors", []),
                            "restater_slugs": r.get("restater_slugs", []),
                            "restater_entries": r.get("restater_entries"),
                            "propagates_core": False,
                        }
                        for r in delta_nodes
                        if "propagates" in r["verdict"]
                    ],
                    "commit": sha if delta_nodes else "none",
                    "deploy_run": None,
                    "problems": [],
                }

            try:
                SW.ROOT = root
                SW.parallel = fake_parallel
                SW.phase = lambda msg: None
                SW.log = lambda msg: None
                SW.safe_run_sleep_node = fake_safe_run
                SW.run_layer_stage3 = fake_stage3
                SW.run_cmd = fake_run_cmd

                w_deltas: list[str] = []
                w_no_deltas: list[str] = []
                layers_sum: list[dict] = []
                halt, _, _, _ = asyncio.run(
                    SW.execute_layer_ripple(
                        "L1",
                        [
                            {"slug": "post-a", "priors": ["origin-n@aaaa1111"]},
                            {"slug": "post-p", "priors": ["origin-n@aaaa1111"]},
                        ],
                        origins=[("origin-n", "aaaa1111")],
                        evaluated={("post-a", "origin-n@aaaa1111"), ("post-p", "origin-n@aaaa1111")},
                        visited_sleep={"origin-n", "post-a", "post-p"},
                        slug_eval_counts={},
                        prior_layer_of_slug={},
                        prior_commit_layer={},
                        latest_commit_of_slug={"origin-n": "aaaa1111"},
                        wave_deltas=w_deltas,
                        wave_no_deltas=w_no_deltas,
                        layers_summary=layers_sum,
                        problems=[],
                        surprise_evaluations=[],
                        concurrency_override=2,
                        drafter_type=types_map["drafter"],
                        translator_type=types_map["translator"],
                        recap_type=types_map["recap"],
                        agent_model="inherit",
                        initial_hop=1,
                    )
                )
                self.assertIsNone(halt)
                self.assertEqual(w_deltas, ["post-p", "post-a"])
                self.assertEqual(w_no_deltas, [])
                # Per-layer summaries still preserve each layer's own verdict
                self.assertEqual(layers_sum[0]["no_delta_slugs"], ["post-a"])
                self.assertEqual(layers_sum[1]["delta_slugs"], ["post-a"])
            finally:
                SW.ROOT = orig_root
                if orig_parallel is not None:
                    SW.parallel = orig_parallel
                if orig_phase is not None:
                    SW.phase = orig_phase
                if orig_log is not None:
                    SW.log = orig_log
                SW.safe_run_sleep_node = orig_safe_run
                SW.run_layer_stage3 = orig_stage3
                SW.run_cmd = orig_run_cmd

    def test_prepare_post_sweep_dir_clears_prior_wave_rounds_and_is_resume_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            for stale in ("_post-wave-sweep", "_post-wave-sweep-r1", "_post-wave-sweep-r2"):
                (work / stale).mkdir(parents=True)
                (work / stale / "notes.md").write_text(f"stale {stale}\n", encoding="utf-8")

            # Round 1 of a new wave clears live _post-wave-sweep AND all prior-wave _post-wave-sweep-r* archives
            p1 = SW.prepare_post_sweep_dir(1, root=root)
            self.assertEqual(p1, work / "_post-wave-sweep")
            self.assertTrue(p1.is_dir())
            self.assertEqual(list(p1.iterdir()), [])
            self.assertFalse((work / "_post-wave-sweep-r1").exists())
            self.assertFalse((work / "_post-wave-sweep-r2").exists())

            # Round 1 writes active artifacts -> Round 2 archives round 1 into _post-wave-sweep-r1
            (p1 / "notes.md").write_text("active round 1\n", encoding="utf-8")
            p2 = SW.prepare_post_sweep_dir(2, root=root)
            self.assertEqual(p2, work / "_post-wave-sweep")
            self.assertEqual((work / "_post-wave-sweep-r1" / "notes.md").read_text(encoding="utf-8"), "active round 1\n")
            self.assertEqual(list(p2.iterdir()), [])

            # Crash-resume during round 2 must preserve _post-wave-sweep-r1 intact and wipe only partial round 2
            (p2 / "partial.tmp").write_text("incomplete r2\n", encoding="utf-8")
            p2_resume = SW.prepare_post_sweep_dir(2, root=root)
            self.assertEqual((work / "_post-wave-sweep-r1" / "notes.md").read_text(encoding="utf-8"), "active round 1\n")
            self.assertEqual(list(p2_resume.iterdir()), [])

    def test_load_sweep_reasons_prefers_live_over_stale_prior_wave_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            (work / "_post-wave-sweep-r1").mkdir(parents=True)
            (work / "_post-wave-sweep-r1" / "sweep-reasons.json").write_text(
                SW.json.dumps({"layer": "S_post", "reasons": {"old-slug": "stale r1"}}),
                encoding="utf-8",
            )
            (work / "_post-wave-sweep-r2").mkdir(parents=True)
            (work / "_post-wave-sweep-r2" / "sweep-reasons.json").write_text(
                SW.json.dumps({"layer": "S_post r2", "reasons": {"old-r2": "stale r2"}}),
                encoding="utf-8",
            )

            # Live active S_post reasons win over any stale _post-wave-sweep-r1 archive
            SW.save_sweep_reasons("S_post", {"cur-sp1": "active r1 reason"}, root=root)
            self.assertEqual(SW.load_sweep_reasons("S_post", root=root), {"cur-sp1": "active r1 reason"})

            # Live active S_post r2 reasons win over stale _post-wave-sweep-r2 while S_post falls through cleanly
            SW.prepare_post_sweep_dir(1, root=root)
            SW.save_sweep_reasons("S_post", {"cur-sp1": "active r1 reason"}, root=root)
            SW.prepare_post_sweep_dir(2, root=root)
            SW.save_sweep_reasons("S_post r2", {"cur-sp2": "active r2 reason"}, root=root)
            self.assertEqual(SW.load_sweep_reasons("S_post", root=root), {"cur-sp1": "active r1 reason"})
            self.assertEqual(SW.load_sweep_reasons("S_post r2", root=root), {"cur-sp2": "active r2 reason"})

    def test_collect_sleep_book_todos_scoped_strictly_to_active_wave(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            book = root / "content" / "book"
            book.mkdir(parents=True)
            (book / "index-of-premises.md").write_text("# Index\n", encoding="utf-8")
            (book / "physics.md").write_text("# Physics\n", encoding="utf-8")
            work = root / "work"
            work.mkdir(parents=True)

            def write_notes(dirname: str, todo_line: str) -> None:
                d = work / dirname
                d.mkdir(parents=True, exist_ok=True)
                (d / "notes.md").write_text(
                    f"# Notes ({dirname})\n\n### For work/todo.md\n- {todo_line}\n\nVERDICT: NO_DELTA | RESTATERS: none\n",
                    encoding="utf-8",
                )

            # Stale prior-wave dirs on disk (like Post #528's leftover when-electrons-think & Post #527's r2)
            write_notes("prior-wave-post", "`_book:index-of-premises`: stale prior-wave Peirce item")
            write_notes("_post-wave-sweep-r2", "`_book:index-of-premises`: stale prior-wave r2 item")
            write_notes("_l1-active-l1", "`_book:physics`: stale prior-wave _l1 archive for single-pass node")

            # Active-wave dirs (active-l1 ran only in L1; re-eval ran in L1 then L2; sp1 ran in S_post r1)
            write_notes("active-l1", "`_book:index-of-premises`: active L1 item")
            write_notes("_l1-re-eval", "`_book:physics`: active archived L1 item for re-evaluated node")
            write_notes("re-eval", "`_book:index-of-premises`: active L2 item")
            write_notes("_post-wave-sweep-r1", "`_book:index-of-premises`: active r1 sweep item")
            write_notes("_post-wave-sweep", "`_book:index-of-premises`: active r2 sweep item")

            (work / "wave.md").write_text(
                "# Sleep Consolidation Wave\n\n"
                "- N: origin-528@11111111\n"
                "- Status: /sleep in progress\n\n"
                "## Sleep Wave (`origin-528@11111111`)\n"
                "- [x] `_plan-consolidation` (NO_DELTA)\n"
                "- [x] `_reverse-link-sweep` (NO_DELTA)\n"
                "- [x] `_post-wave-sweep` (NO_DELTA; `S_post = ∅`)\n\n"
                "## L1 (2)\n"
                "- [x] `active-l1` (Prior: `origin-528@11111111`) (DELTA 22222222; terminal)\n"
                "- [x] `re-eval` (Prior: `origin-528@11111111`) (DELTA 22222222; propagates)\n\n"
                "## L2 (1)\n"
                "- [x] `re-eval` (Prior: `active-l1@22222222`) (DELTA 33333333; terminal)\n\n"
                "## S_post (1)\n"
                "- [x] `sp1` (Prior: `origin-528@11111111`) (DELTA 44444444; terminal)\n\n"
                "## Visited (4)\n- `origin-528`\n- `active-l1`\n- `re-eval`\n- `sp1`\n",
                encoding="utf-8",
            )

            todos = SW.collect_sleep_book_todos(root=root)
            self.assertEqual(list(todos.keys()), ["_book:physics", "_book:index-of-premises"])
            joined_idx = "\n".join(todos["_book:index-of-premises"])
            self.assertIn("active L1 item", joined_idx)
            self.assertIn("active L2 item", joined_idx)
            self.assertIn("active r1 sweep item", joined_idx)
            self.assertIn("active r2 sweep item", joined_idx)
            self.assertNotIn("stale prior-wave Peirce item", joined_idx)
            self.assertNotIn("stale prior-wave r2 item", joined_idx)

            joined_phys = "\n".join(todos["_book:physics"])
            self.assertIn("active archived L1 item for re-evaluated node", joined_phys)
            self.assertNotIn("stale prior-wave _l1 archive for single-pass node", joined_phys)

            # Simulate next wave (Post #529) finishing in 1 clean round while Post #528's dirs still sit on disk
            (work / "post-529-l1").mkdir(parents=True)
            (work / "post-529-l1" / "notes.md").write_text("# Clean\nVERDICT: NO_DELTA | RESTATERS: none\n", encoding="utf-8")
            (work / "_post-wave-sweep" / "notes.md").write_text("# Clean\nVERDICT: NO_DELTA | RESTATERS: none\n", encoding="utf-8")
            (work / "wave.md").write_text(
                "# Sleep Consolidation Wave\n\n"
                "- N: origin-529@55555555\n"
                "- Status: /sleep in progress\n\n"
                "## Sleep Wave (`origin-529@55555555`)\n"
                "- [x] `_plan-consolidation` (NO_DELTA)\n"
                "- [x] `_reverse-link-sweep` (NO_DELTA)\n"
                "- [x] `_post-wave-sweep` (NO_DELTA; `S_post = ∅`)\n\n"
                "## L1 (1)\n"
                "- [x] `post-529-l1` (Prior: `origin-529@55555555`) (NO_DELTA)\n\n"
                "## Visited (2)\n- `origin-529`\n- `post-529-l1`\n",
                encoding="utf-8",
            )
            self.assertEqual(SW.collect_sleep_book_todos(root=root), {})

    def test_resolve_layer_notes_prefer_live_and_run_sleep_node_clears_stale_layer_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            # Stale Dec 29 _l1 archive vs live Dec 31 L1 workspace for the same slug
            (work / "_l1-overlap-slug").mkdir(parents=True)
            (work / "_l1-overlap-slug" / "notes.md").write_text(
                "# Old L1\nVERDICT: NO_DELTA | RESTATERS: none\n",
                encoding="utf-8",
            )
            (work / "overlap-slug").mkdir(parents=True)
            (work / "overlap-slug" / "notes.md").write_text(
                "# Current L1\nVERDICT: DELTA (propagates) | RESTATERS: target-x:10,12\n",
                encoding="utf-8",
            )

            live_entries = SW.parse_restater_entries_from_notes(
                "overlap-slug", src_layer_tag="L1", prefer_live=True, root=root
            )
            self.assertEqual([e["slug"] for e in live_entries], ["target-x"])

            # run_sleep_node in L1 clears stale _l1-overlap-slug; in L2 preserves _l1-overlap-slug and clears stale _l2-overlap-slug
            (work / "_l2-overlap-slug").mkdir(parents=True)
            (work / "_l2-overlap-slug" / "notes.md").write_text("stale l2\n", encoding="utf-8")

            orig_root = SW.ROOT
            orig_agent = getattr(SW, "agent", None)
            orig_verify1 = SW.verify_stage1_node

            async def fake_drafter(**kwargs):
                return {"status": "PASS", "verdict": "NO_DELTA", "sha256": "0" * 64, "log": "notes.md"}

            async def fake_verify1(slug, sha, **kwargs):
                return True, "NO_DELTA", "a" * 64, ""

            try:
                SW.ROOT = root
                SW.agent = fake_drafter
                SW.verify_stage1_node = fake_verify1
                sem = asyncio.Semaphore(1)

                # Running L2 keeps _l1-overlap-slug (earlier layer of active wave) and removes stale _l2-overlap-slug
                res_l2 = asyncio.run(
                    SW.run_sleep_node(
                        {"slug": "overlap-slug", "priors": ["p@11111111"]},
                        sem,
                        layer_label="L2",
                        origins=[("origin-n", "aaaa1111")],
                        drafter_type="drafter-test",
                        translator_type="translator-test",
                        agent_model="inherit",
                    )
                )
                self.assertEqual(res_l2["state"], "DONE")
                self.assertTrue((work / "_l1-overlap-slug").is_dir())
                self.assertFalse((work / "_l2-overlap-slug").exists())

                # Running L1 removes stale _l1-overlap-slug so later archive_prior_workspace("L1") won't collide
                res_l1 = asyncio.run(
                    SW.run_sleep_node(
                        {"slug": "overlap-slug", "priors": ["origin-n@aaaa1111"]},
                        sem,
                        layer_label="L1",
                        origins=[("origin-n", "aaaa1111")],
                        drafter_type="drafter-test",
                        translator_type="translator-test",
                        agent_model="inherit",
                    )
                )
                self.assertEqual(res_l1["state"], "DONE")
                self.assertFalse((work / "_l1-overlap-slug").exists())
            finally:
                SW.ROOT = orig_root
                if orig_agent is not None:
                    SW.agent = orig_agent
                SW.verify_stage1_node = orig_verify1

    def test_compute_next_layer_never_skips_same_layer_comoving_sibling(self):
        """Regression test (Post #529 recap): even when sibling `u` also shipped DELTA
        in the same layer commit under a shared Prior on the cited lines (e.g. a reverse-link
        append leaving a retired verbatim quote untouched), `compute_next_layer` must still
        queue `(u, p@sha)` for a cold Stage 1 Drafter verification pass in the next layer.
        """
        graph_maps = {
            "all_posts": {
                "origin-n",
                "parent-p",
                "sibling-u",
            },
            "links_in": {"parent-p": ["sibling-u"], "sibling-u": ["parent-p"]},
            "links_out": {"parent-p": ["origin-n"], "sibling-u": ["parent-p", "origin-n"]},
            "out_degree": {"origin-n": 2, "parent-p": 1, "sibling-u": 2},
        }
        propagating = [
            {
                "slug": "parent-p",
                "commit_sha": "cfcc7b12",
                "priors": ["origin-n@e85b9887"],
                "restater_slugs": ["sibling-u"],
                "restater_entries": [
                    {
                        "slug": "sibling-u",
                        "loc": "sibling-u:31,33",
                        "lines": [31, 33],
                        "is_new_claim": False,
                    }
                ],
                "propagates_core": False,
            }
        ]
        # Both parent-p and sibling-u were evaluated against origin-n in L1
        evaluated = {
            ("parent-p", "origin-n@e85b9887"),
            ("sibling-u", "origin-n@e85b9887"),
        }
        next_nodes = SW.compute_next_layer(propagating, graph_maps, evaluated)
        self.assertEqual(
            next_nodes,
            [{"slug": "sibling-u", "priors": ["parent-p@cfcc7b12"]}],
        )

        # Once `(sibling-u, parent-p@cfcc7b12)` IS evaluated, it does not re-queue
        evaluated.add(("sibling-u", "parent-p@cfcc7b12"))
        self.assertEqual(SW.compute_next_layer(propagating, graph_maps, evaluated), [])

    def test_project_posts_graph_catalog_flushes_under_pipe_backpressure(self):
        """Regression test (Post #531 /sleep recap): `project-posts-graph.mjs --catalog`
        must let Node's event loop drain piped stdout instead of calling `process.exit(0)`,
        which silently truncated `work/_reverse-link-sweep/catalog.md` at 455/514 posts.
        """
        import re
        import subprocess
        import time

        repo_root = Path(__file__).resolve().parent.parent
        proc = subprocess.Popen(
            [
                "node",
                "scripts/project-posts-graph.mjs",
                "--catalog",
                "--exclude",
                "the-mind-as-a-moving-edge",
            ],
            cwd=str(repo_root),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        time.sleep(0.2)
        out_bytes, err_bytes = proc.communicate(timeout=15)
        self.assertEqual(proc.returncode, 0, msg=err_bytes.decode("utf-8", errors="replace"))
        text = out_bytes.decode("utf-8")
        self.assertTrue(text.endswith("\n"))
        lines = text.splitlines()
        m = re.match(r"^# Corpus Catalog \((\d+) posts included; (\d+) excluded of (\d+) total\)$", lines[0])
        self.assertIsNotNone(m, msg=f"unexpected header: {lines[0] if lines else None}")
        declared = int(m.group(1))
        entry_lines = [l for l in lines[1:] if l.startswith("`")]
        self.assertEqual(len(entry_lines), declared)

    def test_parse_todo_item_keeps_deferred_tooling_non_post(self):
        """Regression test (Post #531 /sleep recap): `[deferred tooling]` notes that cite
        an example post slug must stay non-gating `kind="other"` (`targets=[]`), never
        turning into a `/deep-sleep` post target or being dropped when that slug is visited.
        """
        import importlib.util

        repo_root = Path(__file__).resolve().parent.parent
        spec = importlib.util.spec_from_file_location("check_signoffs_mod", repo_root / "scripts" / "check-signoffs.py")
        cs = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cs)

        raw_line = (
            "- [deferred tooling] `scripts/project-posts-graph.mjs:465-475` calls `process.exit(0)` "
            "before stdout drains, truncating catalog at `the-tightening-loop`."
        )
        valid_posts = {"the-tightening-loop", "the-mind-as-a-moving-edge"}
        parsed = cs.parse_todo_item(raw_line, valid_posts, set())
        self.assertEqual(parsed["kind"], "other")
        self.assertEqual(parsed["targets"], [])
        self.assertTrue(parsed["is_non_gating"])

        filtered = cs.filter_and_dedup_todo_items(
            [raw_line],
            resolved_slugs={"the-tightening-loop"},
            existing_todo_lines=[],
            valid_posts=valid_posts,
            valid_books=set(),
            normalize_actionable=True,
        )
        self.assertEqual(filtered, [raw_line])


if __name__ == "__main__":
    unittest.main()
