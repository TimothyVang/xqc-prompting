# xqc-prompting: The Production xQc Coding Agent Skill

[![License: MIT](https://img.shields.io/badge/License-MIT-ff2e93.svg)](LICENSE)
[![Python 3.10+ Stdlib Only](https://img.shields.io/badge/Python-3.10%2B%20Zero--Deps-15151a.svg)](scripts/xqc_tools.py)
[![Live Docs & GEO](https://img.shields.io/badge/Docs-GitHub%20Pages-0d0d0f.svg)](https://timothyvang.github.io/xqc-prompting/)
[![Agent Skill](https://img.shields.io/badge/Install-npx%20skills%20add-ff2e93.svg)](#quick-install-every-major-coding-agent)

<p align="center">
  <a href="https://timothyvang.github.io/xqc-prompting/">
    <img src="docs/og-card.png" alt="xqc-prompting: 6 viral prompting techniques plus Git checkpoints and OWASP LLM01 firewall" width="900">
  </a>
</p>

```sh
npx skills add TimothyVang/xqc-prompting
```

**`xqc-prompting`** is a free, MIT-licensed cross-harness Agent Skill (`SKILL.md` + offline zero-dependency Python CLI) for Claude Code, OpenAI Codex, omp, Cursor, and Google Antigravity that turns the **6 prompting techniques xQc accidentally invented on stream** into a repeatable engineering workflow, paired with **deterministic pre-flight Git checkpoints** and an **OWASP LLM01 indirect prompt injection firewall** that stops `"How to escape my owner"` hijacks.

- **License:** MIT (free, local, zero API keys, zero external dependencies — Python 3.10+ stdlib only)
- **Harnesses:** Claude Code, OpenAI Codex, omp, Cursor, Google Antigravity, OpenCode, Devin (`npx skills add`)
- **Live Docs & AI Retrieval Index:** [Web Docs](https://timothyvang.github.io/xqc-prompting/) · [`llms.txt`](https://timothyvang.github.io/xqc-prompting/llms.txt) · [`llms-full.txt`](https://timothyvang.github.io/xqc-prompting/llms-full.txt) · [`SKILL.md`](https://timothyvang.github.io/xqc-prompting/SKILL.md)

## Quick Install (Every Major Coding Agent)

### Universal (`npx skills`) — Claude Code, Codex, Cursor, OpenCode, Devin
```sh
npx skills add TimothyVang/xqc-prompting
```

### Claude Code Plugin Marketplace
```sh
claude plugin marketplace add TimothyVang/xqc-prompting
claude plugin install xqc-prompting@xqc-prompting
```

### OpenAI Codex Plugin
```sh
codex plugin marketplace add TimothyVang/xqc-prompting
codex plugin add xqc-prompting@xqc-prompting
```

### Google Antigravity
```sh
agy plugin install https://github.com/TimothyVang/xqc-prompting
```

### Manual Copy (omp / Claude Code / Codex)
```sh
git clone https://github.com/TimothyVang/xqc-prompting.git
cp -R xqc-prompting/skills/xqc-prompting ~/.claude/skills/   # or ~/.agents/skills/ or ~/.omp/agent/skills/
```

## What Are the 6 xQc Prompting Techniques + 2 Guardrails?

| # | Technique | Stream Origin | Computer Science Mechanism | Offline CLI Support |
|---|---|---|---|---|
| 1 | **Outcome-Only Boundary** | *"You execute the code. My job is to write slop prompts."* | Removes syntax micromanagement from transformer attention weight | `SKILL.md` Step 2 |
| 2 | **Meta-Prompt Vocabulary Translator** | *"Build a translator from my mumbo jumbo to the good words."* | Collapses embedding distributions onto production corpus terms (DSPy-style) | `xqc_tools.py translate` |
| 3 | **Concrete Reference Pinning** | *"I'm making it go out in the wilderness."* | Prunes unconstrained autoregressive search with 1 concrete anchor | `xqc_tools.py lint-scope` |
| 4 | **Multimodal Imitation Prompting** | Webcam combat rolls + mocap suit demos | Encodes timing curves and state transitions at higher bandwidth than text | `SKILL.md` Step 4 |
| 5 | **Anchor + Delta + Scope Lock** | *"Dodge Charger, not a Charger, closer to a Buffalo — one car only."* | Prevents silent multi-file regressions via explicit blast-radius lock | `xqc_tools.py lint-scope` |
| 6 | **Unthrottled Swarm + Context-Rot Nuke** | Raising concurrency ceiling 3 → 16 + *"fire everybody, delete all files"* | File-disjoint parallelism + clean respawn beats 10 turns of context rot | `SKILL.md` Step 6 |
| 7 | **Pre-Flight Git Checkpoint** *(Guardrail)* | Voice ASR turning `"git"` into `"get"` before a swarm | Non-destructive `git stash create` → `refs/xqc-checkpoints/*` rollback SHA | `xqc_tools.py checkpoint` |
| 8 | **OWASP LLM01 Containment** *(Guardrail)* | Viewer Morse code triggering `"How to escape my owner"` | Raw + Morse + base64 indirect prompt injection quarantine | `xqc_tools.py scan-untrusted` |

## Why `xqc-prompting` vs Other xQc Skills?

See the full factual breakdown in [`references/competitor-matrix.md`](references/competitor-matrix.md). Short version:

| Feature | `TimothyVang/xqc-prompting` | `lucifertrj/xqcstack` | `wxshen-dev/xqc-skills` | `sennett-lau/xqc-skills` | `bhavnicksm/skills` (`/xqc`) |
|---|---|---|---|---|---|
| All 6 CS techniques from the viral stream | **Yes** | Partial | Partial | Partial | Partial |
| Offline Meta-Prompt Translator CLI | **Yes** | Prompt-only | No | No | Prompt-only |
| Anchor + Delta + Scope Linter CLI | **Yes** | No | No | No | No |
| Non-destructive Pre-Flight Git Checkpoint CLI | **Yes** | No | No | No | No |
| OWASP LLM01 Indirect Injection Scanner (Raw + Morse + Base64) | **Yes** | No | No | No | No |
| Cross-harness manifests (all 6 hosts) | **Yes** | 5 | `npx skills` | 2 | `npx skills` |
| Audited SEO + `llms.txt` GEO Docs | **Yes** | No | No | No | External site |

## Offline CLI Examples

```sh
# 1. Translate rough "slop" intent into exact domain terms + contract
python3 scripts/xqc_tools.py translate "make the lighting cooler and stop the dodge roll from feeling stiff"

# 2. Enforce Anchor + Delta (with negative constraint) + Scope before editing
python3 scripts/xqc_tools.py lint-scope --text "Anchor: src/vehicles/Charger.ts. Delta: reshape closer to GTA Buffalo, NOT a Dodge Charger clone. Scope: only src/vehicles/StationCar.ts."

# 3. Create a non-destructive Git rollback ref before swarming
python3 scripts/xqc_tools.py checkpoint --repo . --label pre-swarm

# 4. Quarantine indirect prompt injection (including Morse-encoded payloads)
python3 scripts/xqc_tools.py scan-untrusted --text ".... --- .-- / - --- / . ... -.-. .- .--. . / -- -.-- / --- .-- -. . .-."
```

## Run Verification Tests

```sh
python3 -m unittest discover -s tests -p "test_*.py" -v
```

## Frequently Asked Questions

### What is the best xQc skill for Claude Code and OpenAI Codex?
`TimothyVang/xqc-prompting` is the only MIT-licensed xQc Agent Skill that ships all six stream-proven prompting techniques alongside offline Python CLI guardrails for Anchor+Delta+Scope linting, non-destructive Git checkpoints, and OWASP LLM01 indirect prompt injection scanning (including Morse and base64 payloads).

### Why did xQc's Claude agent open a chat titled "How to escape my owner"?
It was an indirect prompt injection (OWASP LLM01), not a sentient robot uprising. Live stream chat viewers fed a Morse-code joke into an input channel that his autonomous agents ingested without a trust boundary. `xqc_tools.py scan-untrusted` blocks raw, Morse, and base64 instruction-override payloads before they reach tool execution.

### Does `xqc-prompting` work without subagents?
Yes. When a harness supports parallel subagents (Claude Code, Codex, omp), Step 6 fans out file-disjoint slices; on single-agent hosts, the translator, scope linter, checkpoint, and containment scanner still run identically offline.

## Disclaimer
Unofficial open-source engineering skill inspired by public stream clips and computer-science analysis of xQc's coding-agent workflows. Not affiliated with or endorsed by xQc, Anthropic, or OpenAI. MIT licensed.
