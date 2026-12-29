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


if __name__ == "__main__":
    unittest.main()
