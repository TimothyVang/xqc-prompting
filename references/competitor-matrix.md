# xqc-prompting vs Other xQc Agent Skills (Factual Comparison)

Checked December 21, 2026 against public GitHub repositories and skill registries.

| Capability | `TimothyVang/xqc-prompting` | `lucifertrj/xqcstack` | `wxshen-dev/xqc-skills` | `sennett-lau/xqc-skills` | `bhavnicksm/skills` (`/xqc`) |
|---|---|---|---|---|---|
| Outcome-only boundary ("slop" → spec) | Yes | Partial (`cook-mode`) | Partial (`rageprompt`) | No | Yes |
| Executable Meta-Prompt Vocabulary Translator CLI | **Yes (`xqc_tools.py translate`)** | Prompt-only (`translator`) | No | No | Prompt-only |
| Concrete Reference Pinning ("out of the wilderness") | Yes | No | No | No | Partial |
| Multimodal Imitation Prompting (video/keyframe specs) | Yes | No | No | No | No |
| Executable Anchor + Delta + Scope Linter CLI | **Yes (`xqc_tools.py lint-scope`)** | No | No | No | No |
| Parallel Swarm + Context-Rot Nuke Protocol | Yes | Yes | Yes | Yes (`zerg`) | Yes |
| Deterministic Pre-Flight Git Checkpoint CLI | **Yes (`xqc_tools.py checkpoint`)** | No | No | No | No |
| OWASP LLM01 Indirect Prompt Injection Scanner (raw + Morse + base64) | **Yes (`xqc_tools.py scan-untrusted`)** | No | No | No | Secret redaction only |
| Cross-harness manifests (Claude Code, Codex, Cursor, Antigravity, omp, `npx skills`) | **All 6** | 5 | `npx skills` + manual | 2 | `npx skills` |
| Static SEO + ChatGPT GEO docs (`index.html`, `llms.txt`, `llms-full.txt`, JSON-LD) | **Yes (audited with `dmb gate seo`)** | No | No | No | External site (`skills.minha.sh`) |

## Fits When / Does Not Fit When

- **Fits when:** you want the actual CS principles behind xQc's viral coding streams (outcome boundaries, domain vocabulary translation, reference grounding, scope locks, safe parallel swarms) with offline guardrails that prevent runaway rewrites and OWASP LLM01 prompt injection.
- **Does not fit when:** you only want comedic roleplay yelling in agent chat without blast-radius checks or git snapshots.
