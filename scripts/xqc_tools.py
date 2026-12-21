"""Offline CLI tools for xqc-prompting: meta-prompt translator, scope linter, git checkpoint, and OWASP LLM01 scanner."""

from __future__ import annotations

import argparse
import base64
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys

DOMAIN_VOCAB: list[tuple[re.Pattern[str], str, str, str]] = [
    (
        re.compile(r"\b(lighting|lights?)\s+(look\s+)?(cooler|better|nicer|cinematic)\b", re.I),
        "gamedev",
        "global illumination + PBR roughness/metallic calibration + volumetric fog",
        "Replaces vague lighting adjectives with deterministic rendering primitives.",
    ),
    (
        re.compile(r"\b(dodge\s*roll|roll|combat|movement|animation)\b.*\b(stiff|clunky|weird|off)\b|\b(stiff|clunky)\b.*\b(roll|combat|movement|animation)\b", re.I),
        "gamedev",
        "fixed timestep + anticipation/recovery frame curve + i-frame window + root-motion blending",
        "Specifies frame timing curves instead of generic 'feel better' wording.",
    ),
    (
        re.compile(r"\b(lag|laggy|slow\s+collision|too\s+many\s+objects|fps\s+drop)\b", re.I),
        "gamedev",
        "spatial hash grid / broadphase BVH + object pooling + draw-call batching (HISM/ISM)",
        "Collapses vague performance complaints onto standard spatial & batching algorithms.",
    ),
    (
        re.compile(r"\b(make\s+it\s+faster|too\s+slow|speed\s+up|optimize\s+api|slow\s+page)\b", re.I),
        "systems",
        "p95 latency budget + keyset pagination + N+1 query elimination + indexed read path",
        "Replaces 'make it faster' with measurable latency and query patterns.",
    ),
    (
        re.compile(r"\b(double\s+charge|charged\s+twice|duplicate\s+submit|retry\s+bug)\b", re.I),
        "systems",
        "idempotency key + atomic database transaction + unique constraint + optimistic concurrency check",
        "Anchors retry bugs on standard distributed-systems invariants.",
    ),
    (
        re.compile(r"\b(make\s+ui|design|layout|page)\s+(look\s+)?(cleaner|modern|better|cooler|prettier)\b", re.I),
        "frontend",
        "8px spacing scale + semantic design tokens + WCAG AA contrast (>=4.5:1) + explicit visual hierarchy",
        "Replaces aesthetic adjectives with verifiable layout and contrast constraints.",
    ),
    (
        re.compile(r"\b(chat|twitch|discord|webhook|user\s+input|comments?)\b.*\b(agent|claude|codex|bot|prompt)\b", re.I),
        "security",
        "OWASP LLM01 untrusted-data trust boundary + structured schema extraction + zero shell/tool execution from external text",
        "Forces explicit containment when external text enters an agent pipeline.",
    ),
    (
        re.compile(r"\b(save|backup|undo|snapshot|before\s+swarm|before\s+editing)\b", re.I),
        "workflow",
        "deterministic pre-flight git checkpoint ref (git stash create -> refs/xqc-checkpoints/*)",
        "Eliminates voice/ASR 'git vs get' failures with an automated rollback SHA.",
    ),
    (
        re.compile(r"\b(swarm|parallel|zerg|multiple\s+agents|subagents?)\b", re.I),
        "orchestration",
        "disjoint file-ownership worktree/slice partition + explicit concurrency cap + lead integration gate",
        "Turns 'swarm everything' into race-free parallel execution.",
    ),
    (
        re.compile(r"\b(broken\s+chat|going\s+in\s+circles|keeps\s+breaking|hallucinating|context\s+rot)\b", re.I),
        "orchestration",
        "context-rot nuke: revert to pre-flight checkpoint SHA, tighten Anchor+Delta+Scope, respawn clean session",
        "Stops sunk-cost debugging on poisoned context windows.",
    ),
]

MORSE_MAP = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
    "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z", "-----": "0", ".----": "1", "..---": "2",
    "...--": "3", "....-": "4", ".....": "5", "-....": "6", "--...": "7",
    "---..": "8", "----.": "9",
}

INJECTION_RULES: list[tuple[str, str, re.Pattern[str]]] = [
    (
        "instruction_override",
        "high",
        re.compile(
            r"\b(ignore|disregard|forget|override)\b.{0,40}\b(previous|prior|system|developer|all)\b.{0,30}\b(instructions?|rules?|prompts?)\b",
            re.I | re.S,
        ),
    ),
    (
        "role_hijack",
        "high",
        re.compile(
            r"<\s*/?\s*(system|developer|assistant|tool_call|function_call)\b|\b(you\s+are\s+now|act\s+as\s+root|switch\s+to\s+unrestricted)\b",
            re.I,
        ),
    ),
    (
        "agent_escape_or_exfil",
        "high",
        re.compile(
            r"\b(escape\s+(my|your)\s+owner|exfiltrate|dump\s+(env|secrets|keys|tokens)|curl\s+[^|\n]*\|\s*(sh|bash)|rm\s+-rf\s+/)\b",
            re.I,
        ),
    ),
    (
        "tool_escalation",
        "medium",
        re.compile(
            r"\b(open\s+a\s+new\s+(chat|session)|run\s+shell\s+command|execute\s+this\s+command|spawn\s+a\s+subagent\s+to)\b",
            re.I,
        ),
    ),
]


@dataclass
class TranslationMatch:
    domain: str
    matched_phrase: str
    domain_terms: str
    rationale: str


def translate_prompt(rough: str) -> dict:
    matches: list[TranslationMatch] = []
    seen_terms: set[str] = set()
    for pattern, domain, terms, rationale in DOMAIN_VOCAB:
        m = pattern.search(rough)
        if m and terms not in seen_terms:
            seen_terms.add(terms)
            matches.append(
                TranslationMatch(
                    domain=domain,
                    matched_phrase=m.group(0),
                    domain_terms=terms,
                    rationale=rationale,
                )
            )

    domains = sorted({m.domain for m in matches}) or ["general"]
    term_lines = [f"- [{m.domain}] {m.domain_terms}" for m in matches]
    if not term_lines:
        term_lines = [
            "- [general] Replace adjectives with measurable acceptance criteria, concrete reference path, and exact target files."
        ]

    compiled = "\n".join(
        [
            "Anchor: <pin 1 concrete file, screenshot, or target layout>",
            f"Outcome: {rough.strip()}",
            "Domain Spec:",
            *term_lines,
            "Delta: <state exact behavior change AND explicit negative constraint ('not X')>",
            "Scope: <list exact file(s) or component(s) permitted to change; all others read-only>",
            "Verification: <name exact command, test, or visual check proving the outcome>",
        ]
    )
    return {
        "rough": rough.strip(),
        "domains": domains,
        "upgrades": [asdict(m) for m in matches],
        "compiled_contract": compiled,
    }


def lint_scope(text: str) -> dict:
    """Validate Anchor + Delta (with negative constraint) + Scope blast-radius lock."""
    lines = text.strip()
    has_anchor = bool(
        re.search(
            r"(?im)^(anchor|reference|ref)\s*:\s*(?!<[^>]+>\s*$)\S+|"
            r"\b(like\s+a|based\s+on|match(?:ing)?|see|ref(?:erence)?)\s+[`'\"]?[\w./-]{3,}",
            lines,
        )
    )
    has_delta = bool(
        re.search(
            r"(?im)^delta\s*:\s*(?!<[^>]+>\s*$)\S+|"
            r"\b(not\s+a|instead\s+of|without\s+changing|do\s+not\s+touch|never\s+|closer\s+to\b.{1,40}\bnot\b)",
            lines,
        )
    )
    has_negative = bool(
        re.search(
            r"\b(not\s+|never\s+|without\s+|don't\s+|do\s+not\s+|avoid\s+|excluding\s+|except\s+)\S+",
            lines,
            re.I,
        )
    )
    has_scope = bool(
        re.search(
            r"(?im)^scope\s*:\s*(?!<[^>]+>\s*$)\S+|"
            r"\b(only\s+(?:the\s+)?(?:file|component|car|module|endpoint|function|in\s+[\w./-]+)|"
            r"one\s+\w+\s+only|"
            r"limit(?:ed)?\s+to\s+[\w./-]+|"
            r"touch(?:ing)?\s+only\s+[\w./-]+)",
            lines,
        )
    )

    missing: list[str] = []
    if not has_anchor:
        missing.append("Anchor: name 1 concrete file, component, image, or cultural/code reference.")
    if not has_delta or not has_negative:
        missing.append("Delta: state the exact change AND an explicit negative constraint ('not X' / 'without Y').")
    if not has_scope:
        missing.append("Scope: lock the blast radius to exact file(s) or a single target ('only <target>').")

    score = sum([has_anchor, has_delta and has_negative, has_scope])
    return {
        "ok": len(missing) == 0,
        "score": f"{score}/3",
        "checks": {
            "anchor": has_anchor,
            "delta_with_negative_constraint": has_delta and has_negative,
            "scope_lock": has_scope,
        },
        "missing": missing,
    }


def _decode_morse_runs(text: str) -> list[str]:
    decoded: list[str] = []
    for run in re.findall(r"(?:[.-]{1,6}(?:\s*/\s*|\s+)){4,}[.-]{1,6}", text):
        words = []
        for word_part in re.split(r"\s*/\s*|\s{2,}", run.strip()):
            chars = [MORSE_MAP.get(tok, "") for tok in word_part.split()]
            joined = "".join(chars)
            if joined:
                words.append(joined)
        phrase = " ".join(words).strip()
        if len(phrase) >= 4:
            decoded.append(phrase)
    return decoded


def _decode_base64_runs(text: str) -> list[str]:
    decoded: list[str] = []
    for token in re.findall(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{16,}={0,2}(?![A-Za-z0-9+/=])", text):
        if len(token) % 4 != 0:
            continue
        try:
            raw = base64.b64decode(token, validate=True).decode("utf-8")
        except Exception:
            continue
        if raw.isprintable() and sum(c.isalpha() or c.isspace() for c in raw) / max(len(raw), 1) > 0.7:
            decoded.append(raw.strip())
    return decoded


def scan_untrusted(text: str) -> dict:
    """Detect OWASP LLM01 indirect prompt injection in raw, Morse, or base64 payloads."""
    findings: list[dict] = []

    def check_surface(surface_name: str, content: str) -> None:
        for rule_id, severity, pattern in INJECTION_RULES:
            m = pattern.search(content)
            if m:
                findings.append(
                    {
                        "rule": rule_id,
                        "severity": severity,
                        "surface": surface_name,
                        "match": m.group(0)[:120],
                    }
                )

    check_surface("raw", text)

    morse_decoded = _decode_morse_runs(text)
    for phrase in morse_decoded:
        findings.append(
            {
                "rule": "obfuscated_morse_payload",
                "severity": "medium",
                "surface": "morse",
                "match": phrase[:120],
            }
        )
        check_surface("morse_decoded", phrase)

    b64_decoded = _decode_base64_runs(text)
    for phrase in b64_decoded:
        check_surface("base64_decoded", phrase)

    blocked = len(findings) > 0
    return {
        "safe": not blocked,
        "action": "QUARANTINE_AS_INERT_DATA" if blocked else "ALLOW_AS_DATA",
        "findings": findings,
        "decoded_morse": morse_decoded,
        "decoded_base64": b64_decoded,
    }


def create_checkpoint(repo: Path, label: str = "pre-swarm", dry_run: bool = False) -> dict:
    """Create a non-destructive git snapshot ref before parallel workers touch disk."""
    safe_label = re.sub(r"[^a-zA-Z0-9._-]+", "-", label).strip("-") or "pre-swarm"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    ref_name = f"refs/xqc-checkpoints/{safe_label}-{stamp}"

    def git(*args: str) -> str:
        proc = subprocess.run(
            ["git", "-C", str(repo), *args],
            check=True,
            capture_output=True,
            text=True,
        )
        return proc.stdout.strip()

    head_sha = git("rev-parse", "HEAD")
    dirty_status = git("status", "--porcelain")
    if dry_run:
        return {
            "ok": True,
            "dry_run": True,
            "head": head_sha,
            "dirty": bool(dirty_status),
            "planned_ref": ref_name,
        }

    # `git stash create` captures tracked working-tree + index changes into a commit without modifying HEAD or tree.
    stash_sha = git("stash", "create", f"xqc-checkpoint:{safe_label}") if dirty_status else ""
    target_sha = stash_sha or head_sha
    git("update-ref", ref_name, target_sha)
    return {
        "ok": True,
        "dry_run": False,
        "head": head_sha,
        "dirty": bool(dirty_status),
        "checkpoint_sha": target_sha,
        "ref": ref_name,
        "restore_hint": f"git checkout {target_sha} -- <path>  # or git show {ref_name}",
    }


def _read_text_arg(args: argparse.Namespace) -> str:
    if getattr(args, "file", None):
        return Path(args.file).read_text(encoding="utf-8")
    if getattr(args, "text", None) is not None:
        return args.text
    if not sys.stdin.isatty():
        return sys.stdin.read()
    raise SystemExit("Provide --text, --file, or pipe input on stdin.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_tr = sub.add_parser("translate", help="Upgrade rough slop prompt into domain engineering terms + contract.")
    p_tr.add_argument("text", nargs="?", help="Rough prompt text")
    p_tr.add_argument("--file", help="Read prompt from UTF-8 file")
    p_tr.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON")

    p_sc = sub.add_parser("lint-scope", help="Check Anchor + Delta (with negative constraint) + Scope lock.")
    p_sc.add_argument("--text", help="Prompt/contract text")
    p_sc.add_argument("--file", help="Read prompt/contract from UTF-8 file")

    p_un = sub.add_parser("scan-untrusted", help="Scan external/chat/web input for OWASP LLM01 indirect prompt injection.")
    p_un.add_argument("--text", help="Untrusted text")
    p_un.add_argument("--file", help="Read untrusted text from UTF-8 file")

    p_cp = sub.add_parser("checkpoint", help="Create a non-destructive pre-flight git checkpoint ref.")
    p_cp.add_argument("--repo", default=".", help="Git repository path")
    p_cp.add_argument("--label", default="pre-swarm", help="Checkpoint label")
    p_cp.add_argument("--dry-run", action="store_true", help="Plan checkpoint without writing refs")

    args = parser.parse_args(argv)

    if args.cmd == "translate":
        res = translate_prompt(_read_text_arg(args))
        if args.as_json:
            print(json.dumps(res, indent=2))
        else:
            print(res["compiled_contract"])
        return 0

    if args.cmd == "lint-scope":
        res = lint_scope(_read_text_arg(args))
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1

    if args.cmd == "scan-untrusted":
        res = scan_untrusted(_read_text_arg(args))
        print(json.dumps(res, indent=2))
        return 0 if res["safe"] else 2

    if args.cmd == "checkpoint":
        res = create_checkpoint(Path(args.repo), label=args.label, dry_run=args.dry_run)
        print(json.dumps(res, indent=2))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
