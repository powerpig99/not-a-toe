# Grok Build Implementation Plan for Event-Driven On-Demand Bot Dispatching (`/wake`, `/sleep`, `/deep-sleep`, `/scout`, `/media`, and `/publish`)

> **Canonical Generic Specification:** [`docs/wave-refinement-plan.md`](../wave-refinement-plan.md)  
> **Companion Essays:** [`On-Demand Contexts Keep Coherence at One Step`](../../content/posts/on-demand-contexts-keep-coherence-at-one-step.md), [`Boundary-Condition Graphs as Memory and Control in Recursive Formal Systems`](../../content/posts/boundary-condition-graphs-as-memory-and-control-in-recursive-formal-systems.md) & [`Modular Feedback Loops and Dynamic Residual Networks`](../../content/posts/dynamic-resnet-of-skill-loops.md)  
> **Runtime:** Grok Build. The desktop app exposes `Task`, `GenerateImage`, `WebSearch`, `WebFetch` (through `GetDynamicTools` / `CallDynamicTool` in the `cursor` namespace), `Read`, `Shell`, and `AskQuestion`. The terminal CLI (`grok`) exposes `spawn_subagent`, `image_gen`, `image_edit`, `web_search`, `read_file`, and `ask_user_question`. A Grok Build Project session has the desktop tools except `Task`, and opens subagents with `CreateAgent`. §2 maps all three.  
> **Scope:** Every project command the Operator invokes in Grok Build. Work happens in the shared checkout `/Users/jingliang/Projects/not-a-toe`, which Antigravity and Claude Code also use, so a concurrent `/sleep` or `/deep-sleep` from another runtime may own `work/wave.md`.  
> **Skills:** Read each skill from its canonical path `~/.grok/skills/<name>/SKILL.md`. The CLI discovers that folder natively; the desktop app discovers the same files through the symlinks in `~/.cursor/skills/` and `~/.claude/skills/`. The house rule is `~/.grok/skills/ontological-clarity/SKILL.md` → `/Users/jingliang/Projects/ontological-clarity`.  
> **Cover Generator (Operator, 2027-01-02):** In Grok Build, **Grok Imagine** is the default generator for every cover (§4), as `AGENTS.md` §2 records. All other cover invariants (size, format, novelty, no text, `STYLES.md` registration) still apply.

---

## 1. Mapping Generic Workflow Roles to Grok Build Native Primitives

Each **Bot** (`base model + charter + skills`) is one fresh subagent opened on demand. The **Main Agent** (the session with the Operator) is the **`Dispatcher` & `Assembler`**. Only tasks go to subagents; decisions return to the Operator. Task tiers, the Pre-Escalation Verification Gate, and `/recap` apply as defined in `wave-refinement-plan.md` §1.0–1.0.1 and §4.5. Stage procedures live in the skills and charters; this table names only what realizes each one.

| Generic Stage / Role | Grok Build Realization | Runtime Notes |
| :--- | :--- | :--- |
| **Stage 0 (`/wake` Probe, Evaluation & Operator Sign-Off)** | Main Agent; sign-off via `AskQuestion` (CLI: `ask_user_question`) or direct chat | Fetch X posts via `curl -sL "https://api.fxtwitter.com/<user>/status/<id>"` (fallback `https://cdn.syndication.twimg.com/tweet-result?id=<id>&token=a`) and Grok shares via `curl -sL "https://grok.com/rest/app-chat/share_links/<id>"`. The desktop shell sandbox blocks network by default, so request network permission on that call. Print the full evaluation in chat before asking for sign-off. |
| **Stage 1 Maker (`Drafter`)** | One fresh subagent per post, charter `docs/charters/drafter.md` | Verify with `python3 scripts/check-signoffs.py --stage1 <slug>`. On `STATUS: REOPEN_STAGE1`, open a fresh `Drafter` on the T-items in `work/<slug>/notes.md`. |
| **Stage 2 Maker (`Translator`)** | One fresh subagent per post, charter `docs/charters/translator.md` | Starts only after `--stage1` passes. |
| **Cover Art (New Post `N`)** | Main Agent calls **Grok Imagine** (§4) | May run while a background `Drafter` or `Translator` works, once the cut is settled. |
| **Stage 3 (`Dispatcher` / `Assembler`)** | Main Agent | Write `walkthrough.md` in the current agent's store (the `Current agent's store` path in the session info), or `work/<slug>/walkthrough.md` when no store exists. Always pass it explicitly: `python3 scripts/audit-post.py <slug> --walkthrough <path>`, because auto-discovery only searches Antigravity's folders. Commit, push, `bash scripts/watch-deploy.sh`, and the live `curl -sI` check need network access outside the sandbox. Verify the live page with the browser tools when available. |
| **`/sleep`** | Main Agent dispatches each node manually | `scripts/sleep-workflow.py` needs Antigravity's `run_workflow`. Follow the manual steps in `~/.grok/skills/sleep/SKILL.md`, running at most `W` subagents at once. |
| **`/deep-sleep`** | Desktop: one fresh `batch-dispatcher` subagent per batch (`docs/charters/batch-dispatcher.md`). CLI and Project: Main Agent runs the batch loop itself | `scripts/deep-sleep-workflow.py` needs `run_workflow`. Desktop subagents can open their own subagents. CLI subagents cannot nest, and Project workers report only after their dispatcher's turn ends, so in both the Main Agent dispatches each node itself, follows the `batch-dispatcher` charter's steps directly, and checkpoints with `/bridge` before compaction. |
| **`/recap`** | One fresh subagent, charter `docs/charters/recap.md` | Escalate only remaining `open_issues > 0`. |
| **`/scout`** | One `Planner` subagent kept across cycles; one fresh `Scouter` per cycle | The Main Agent routes each cycle back to the same `Planner` with a pointer-only `STATUS:` line. |

On any `STATUS: HOLD`, surface the logged file, line, and passage to the Operator, who decides whether to route the step to another model or runtime or to author it directly. Report a stalled subagent to the Operator instead of opening a duplicate on the same files. Treat a harness interruption as an Operator decision only when the Operator states one in words.

---

## 2. Subagent Primitives & Tool-Word Mapping

| Purpose | Desktop | CLI |
| :--- | :--- | :--- |
| Open a fresh role | `Task(subagent_type="generalPurpose")` | `spawn_subagent` (default general-purpose type, `isolation: "none"`) |
| Route a turn to the same role (`routed by the Dispatcher`) | `Task(resume="<agentId>")` after it finishes | `spawn_subagent(resume_from="<id>")` after it finishes |
| Parallel fan-out | Several `Task` calls in one message | `run_in_background: true`, then `wait_commands_or_subagents` / `get_command_or_subagent_output` |
| State check and retirement | A returned `Task` is finished; retire it by never resuming its id | A completed subagent is finished; stop a running one with `kill_command_or_subagent` |
| `the ontological-clarity skill` | `~/.grok/skills/ontological-clarity/SKILL.md` | same |
| `web search` / `URL fetch` | `WebSearch` / `WebFetch` | `web_search` / `web_fetch` (off by default; use `curl -sL` when absent) |
| `reading the image files directly` (and `read_file` in skills) | `Read` | `read_file` |

- Open every role in a fresh context. Never use `resume="self"`, which copies the dispatcher's history. Leave the model unset so the subagent inherits the session's model, unless the Operator names one. Keep subagents local, in the shared checkout.
- Inside a desktop `batch-dispatcher`, launch children with `run_in_background: false` in one parallel message, so their results return within the same turn. Ending that subagent's turn to wait would hand control back to the Main Agent early. The same applies to its deploy watch.
- The subagent's first action is to read `/Users/jingliang/Projects/not-a-toe/docs/charters/<role>.md`. Never retype or paraphrase the charter, sign-off lines, or verdict tokens. The prompt carries only the tool-word mapping above and pointer-level facts (slug, mode, layer, active `Prior` slugs with commits, work folder, file paths, date). Never pass pre-filled hashes, and never point a `Drafter` at `work/wave.md`.
- Tell `Planner`, `Drafter`, and `Translator` not to use web search, URL fetch, or external `curl`. External research enters only through `Scouter`.
- Every child returns only the one-line `STATUS: ... log=<path>` its charter specifies. Details stay in the log files.

### 2.1 Grok Build Project Sessions (`CreateAgent`)

The other tools keep their Desktop mapping. `GenerateImage` takes a required `description`, an optional `aspect_ratio` (`"16:9"` is the widest offered, so §4's crop applies), and `reference_image_paths` as an array.

- **Open:** `CreateAgent(prompt=..., machine={"type": "same_vm"})`. Always pass `same_vm`: the default is a new cloud VM, which cannot see `~/.grok/skills/` or the gitignored `work/`. Omit `subagent_type` and never use `fork_from`. An unset `model` takes the Project's default worker model.
- **Wait:** `CreateAgent` is asynchronous and returns an `agent_id` at once. Open up to `W` workers, then end the turn; each report arrives in a later turn. Do not poll. The worker sends its `STATUS:` line with `SendToAgent(agent_id="parent", title=..., message=...)`, since the Main Agent sees only what is sent there.
- **Resume:** `SendToAgent(agent_id="<id>", title=..., message=...)` once that worker has reported, because a message sent mid-turn is read immediately. Check state with `GetAgentStatus`, stop a running worker with `StopAgent`, and retire one by never messaging it again.
- **Git:** Tell workers to leave commits and pushes to the Main Agent and to create no branch or PR, even when their harness asks for one. The Main Agent commits on `main` and runs `git push origin main`.

---

## 3. Sharing the Checkout with Other Runtimes

- Before writing tracked files, check `git status --short`, `.git/index.lock`, and `work/wave.md`. An active `/sleep` or `/deep-sleep` pauses at its Stage 3 when it finds unrelated dirty tracked files or staged entries, so keep tracked edits and their commit close together.
- Stage only the exact paths this run changed and confirm `git diff --cached --name-only` before committing. Invoking `/wake`, `/sleep`, `/deep-sleep`, or `/publish` authorizes the commit and push those workflows define.
- In `/wake`, leave a `work/wave.md` owned by an active or pending-recap `/deep-sleep` untouched, and never run `--clean-sleep` or remove `work/_logs/` or other runs' `work/<slug>/` folders.

---

## 4. Cover Art with Grok Imagine

The Operator's sign-off on a new post, or an invocation of `/media` or `/publish`, is the explicit request for the cover images that workflow requires.

1. **Generate.** Choose a fresh medium against `assets/covers/STYLES.md`. Call `GenerateImage` (CLI: `image_gen`) with `aspect_ratio: "21:9"` if the tool offers it, otherwise `"16:9"`. With 16:9, ask for a wide panoramic composition that keeps every important element inside the middle three quarters of the height, since the crop removes about 24% of it. Describe what is in the scene in positive terms and keep it free of lettering, seals, and logos.
2. **Inspect.** Read the generated file at the path the tool returns. Check for stray text, broken structure, and whether the scene carries the cut. To fix one detail, regenerate with the earlier image as a reference (`reference_image_paths`; CLI: `image_edit`).
3. **Fit and encode.** Crop to 21:9 at full width, choosing the vertical offset that keeps the subject, then write a `1344×576` progressive JPEG. Stage it in `work/<slug>/cover.jpg` and copy it to `assets/covers/<slug>.jpg` at Stage 3.

   ```bash
   python3 - "<generated image>" "work/<slug>/cover.jpg" 0.5 <<'EOF'
   import io, sys
   from PIL import Image
   src, dst, pos = sys.argv[1], sys.argv[2], float(sys.argv[3])  # pos: 0 = top, 0.5 = center, 1 = bottom
   im = Image.open(src).convert("RGB")
   w, h = im.size
   cw, ch = min(w, round(h * 21 / 9)), min(h, round(w * 9 / 21))
   x, y = (w - cw) // 2, round((h - ch) * pos)
   out = im.crop((x, y, x + cw, y + ch)).resize((1344, 576), Image.Resampling.LANCZOS)
   for q in (85, 82, 80, 76, 72, 68, 64):
       buf = io.BytesIO()
       out.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
       if buf.tell() <= 300 * 1024:
           break
   open(dst, "wb").write(buf.getvalue())
   print(f"{w}x{h} crop y={y}..{y + ch} -> 1344x576 q={q} {buf.tell() / 1024:.1f} KB")
   EOF
   ```

   If `python3` lacks Pillow, use `/Users/jingliang/.gemini/antigravity/scratch/qwen-image-2.1/.venv/bin/python`.
4. **Register.** Inspect the cropped file once more, then add it to both `Style families (used)` and `Inventory` in `assets/covers/STYLES.md`, noting the source, e.g. `(Grok Imagine, 16:9 1280×720 crop y=86..635 resized to 21:9 1344×576, 220 KB)`.
5. **Fallback.** Use `python3 scripts/generate-cover.py <slug> --prompt "..."` only when the Imagine tool is missing or unavailable in the session. If Imagine blocks a prompt, tell the Operator and offer another direction.

---

## 5. Decoupled Media (`/media`) & Publishing (`/publish`)

Follow `~/.grok/skills/media/SKILL.md` and `~/.grok/skills/publish/SKILL.md` with their `references/*.md`; full detail is in `studio/kits/shared/library/workflow.md` (`wave-refinement-plan.md` §8). Wherever they call for `image-generator` or Nano Banana for the `1:1` companion art, use Grok Imagine:

- **Post run:** `GenerateImage` with `aspect_ratio: "1:1"`, `reference_image_paths` set to the absolute path of `assets/covers/<slug>.jpg`, and its `STYLES.md` description in the prompt. In the CLI, a single-image `image_edit` keeps its input's aspect ratio, so pass a square crop of the cover's most representative region as the reference.
- **Non-post run:** `GenerateImage` (CLI: `image_gen`) at `"1:1"` in a fresh medium.
- Save the result as JPEG at `studio/runs/<id>/pub/_square_art.jpg`, upscaled to `1024×1024` if smaller, and check it visually for text and style match.

Handoffs with Grok Bot's `Dispatcher` carry only the path and `sha256` of `studio/post/_ask-<YYYYMMDD>-<topic>/HANDOFF.md` and `RESULT.md` beside it (plan §8.2), over `bash scripts/grokbot-server.sh start|status|stop` and `bash scripts/grokbot-msg.sh send|check|verify`.
