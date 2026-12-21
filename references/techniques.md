# The 6 xQc Prompting Techniques + 2 Production Guardrails

Reference guide for [`SKILL.md`](../SKILL.md). Grounded in the December 2026 xQc coding-agent streams (Claude Code, OpenAI Codex / GPT-6.3 Astra) and the computer-science breakdown in [*He Invented New Prompt Techniques… and They Actually Work*](https://www.youtube.com/watch?v=j2Ihl57xlFo).

## 1. Outcome-Only Abstraction Boundary ("Slop Prompting")

- **Mechanism:** Inside transformer attention, low-level syntax micromanagement (dictating variable names, helper shapes, half-baked boilerplate) competes for attention weight against the actual goal.
- **Rule:** Human specifies observable outcomes, edge cases, and feel. Agent owns file edits, helper decomposition, syntax, and verification.
- **Before:** `"Create a helper function formatCarSpeed(mph: number) with a const factor = 1.609 and wire it into CarHud.tsx line 42..."`
- **After:** `"Show live speed in km/h on the car HUD, clamped to >= 0, and verify it updates during acceleration without flickering."`

## 2. Meta-Prompt Vocabulary Translator (DSPy-Style)

- **Mechanism:** Vague phrases (*"make the lighting look cooler"*) spread token probability across thousands of mediocre tutorials. Exact domain terms (*"global illumination"*, *"fixed timestep"*, *"spatial hash grid"*) collapse the distribution onto production-grade patterns from the training corpus.
- **CLI:** `python3 scripts/xqc_tools.py translate "make the lighting cooler and stop the combat dodge roll from feeling stiff"`

| Domain | Rough "slop" phrase | Production domain vocabulary |
|---|---|---|
| GameDev | "make lighting look cooler" | `global illumination`, PBR roughness/metallic calibration, volumetric fog |
| GameDev | "dodge roll feels stiff" | `fixed timestep`, anticipation/recovery frame curve, i-frame window, root-motion blend |
| GameDev | "too much lag with objects" | `spatial hash grid`, broadphase BVH, object pooling, HISM/ISM draw-call batching |
| Systems | "make the page faster" | p95 latency budget, keyset pagination, N+1 query elimination, covering index |
| Systems | "button charged me twice" | `idempotency key`, atomic transaction, unique constraint, optimistic concurrency |
| Frontend | "make the UI cleaner" | 8px spacing scale, semantic design tokens, WCAG AA `>= 4.5:1` contrast |
| Security | "connect Twitch chat to my agent" | OWASP LLM01 untrusted-data trust boundary, schema-only extraction, zero shell execution |

## 3. Concrete Reference Grounding ("Out of the Wilderness")

- **Mechanism:** Every unspecified design dimension multiplies the branching factor of unconstrained autoregressive search.
- **Rule:** Pin **one** concrete artifact before writing line 1: a screenshot, target layout, existing component path, or reference spec. One concrete reference prunes ~99% of dead-end paths.

## 4. Multimodal Imitation Prompting

- **Mechanism:** In robotics and vision-language models, a 3–5 second demonstration encodes acceleration curves, pose transitions, recovery frames, and rhythm at a bandwidth plain text cannot match.
- **Rule:** For animations, combat feel, camera curves, or UI transitions, pass a short clip or keyframe strip and ask the agent to extract frame timing, easing, and state transitions before coding.

## 5. Anchor + Delta + Scope (Blast-Radius Lock)

- **Mechanism:** Most broken AI pull requests happen because the agent silently refactors adjacent files.
- **Template:**
  ```text
  Anchor: src/vehicles/Charger.ts (Dodge Charger baseline)
  Delta: reshape silhouette closer to a GTA Buffalo; NOT a literal Dodge Charger clone
  Scope: only src/vehicles/StationCar.ts (the single car in front of the BP station); all other files read-only
  ```
- **CLI:** `python3 scripts/xqc_tools.py lint-scope --text "..."`

## 6. Unthrottled Parallel Swarm + Context-Rot Nuke

- **Harness concurrency:** Check whether your harness caps subagents at an artificial default (e.g. 3). When a task cleanly splits into disjoint file-owned slices, fan them out in parallel inside your token/CPU budget; keep shared types and merges sequential on the lead.
- **Context-rot nuke:** After 2 failed patch loops in the same thread, contradicting diffs poison attention. Revert to the pre-flight Git checkpoint SHA, tighten Anchor + Delta + Scope, and spawn a fresh session instead of arguing for 10 more turns.
