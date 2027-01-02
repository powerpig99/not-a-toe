# Role Charters

> **Generic specification:** [`docs/wave-refinement-plan.md`](../wave-refinement-plan.md)  
> **Runtime registration:** [`docs/adapters/antigravity.md`](../adapters/antigravity.md), [`docs/adapters/claude-code.md`](../adapters/claude-code.md), [`docs/adapters/grok-build.md`](../adapters/grok-build.md)

One file per role holds that role's charter, the text a runtime loads into a fresh context to start the bot (`Bot = base model + charter + skills`, plan §1). The charters are runtime-neutral: they name the house rule only as the ontological-clarity skill and name tools by what they do. Each adapter maps those names to its own primitives, tool names and paths, and registers each role with its runtime; no charter text lives in an adapter.

Tool words each adapter maps: **the ontological-clarity skill** (the house-rule file as its runtime reaches it), **web search** and **URL fetch** (open-internet tools), **reading the image files directly** (a multimodal file read of a rendered still or contact sheet), and **routed by the Dispatcher** (the runtime's way of sending a debate turn to a running role).

## Essay pipeline (plan §3, §4.3, §4.5)

- [`drafter`](drafter.md), [`translator`](translator.md), [`recap`](recap.md), [`batch-dispatcher`](batch-dispatcher.md)

## Orthogonal Planning Cycle (plan §6)

- [`planner`](planner.md), [`scouter`](scouter.md)

## Retired Cold Critic Charters (2026-11-09)

Cold critic roles (`critic`, `stylist`, `evaluator`, and `recap-critic`) were retired on 2026-11-09 (`docs/wave-refinement-plan.md` §1) and remain in git history.

## Media (plan §8)

No media charters: since 2026-11-10 the Mac media workflow runs directly via the decoupled `/media` (production and local staging) and `/publish` (multi-platform publishing and site embedding) skills (`~/.grok/skills/{media,publish}/SKILL.md`), backed by deterministic scripts in `studio/kits/shared/` (`docs/wave-refinement-plan.md` §8). The retired local media charters (`script-*`, `audio-*`, `infographic-*`, `film-*`, `publish*`) remain in git history.
