"""Deterministic validator for Timothy's X launch copy (character limits, voice rules, links, hashtags)."""

from __future__ import annotations

from pathlib import Path
import re
import sys

BANNED_HYPE = ("revolutionary", "game-changer", "unlock", "dive into")
ALLOWED_CAPS = {
    "FREE", "WHY", "WORSE", "NOT", "ONE",
    "AI", "OWASP", "LLM01", "MIT", "API", "ASR", "CLI", "SEO", "GEO", "X",
    "TimothyVang", "ClaudeCode", "AgentSkills",
}


def x_char_len(text: str) -> int:
    # X counts every http(s) URL as 23 characters via t.co shortening.
    replaced = re.sub(r"https?://\S+", "x" * 23, text.strip())
    return len(replaced)


def _validate_post(idx: int, text: str) -> list[str]:
    errs: list[str] = []
    n = x_char_len(text)
    if n > 280:
        errs.append(f"Post #{idx} exceeds 280 chars ({n}): {text[:60]}...")
    if "—" in text or ";" in text:
        errs.append(f"Post #{idx} contains banned em-dash or semicolon.")
    if "'" in text or "’" in text:
        errs.append(f"Post #{idx} contains apostrophe (Timothy voice drops apostrophes).")
    low = text.lower()
    errs.extend(f"Post #{idx} contains banned hype word: {hype}" for hype in BANNED_HYPE if hype in low)
    hashtags = re.findall(r"#[A-Za-z0-9_]+", text)
    if len(hashtags) > 2:
        errs.append(f"Post #{idx} has >2 hashtags ({hashtags}).")
    without_urls = re.sub(r"https?://\S+", "", text)
    for token in re.findall(r"\b[A-Za-z0-9]+\b", without_urls):
        if any(c.isupper() for c in token) and token not in ALLOWED_CAPS:
            errs.append(f"Post #{idx} has unexpected uppercase token '{token}' (allowed: {sorted(ALLOWED_CAPS)}).")
    return errs


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: check_x_launch.py <path-to-X_LAUNCH.md>", file=sys.stderr)
        return 2

    raw = Path(argv[1]).read_text(encoding="utf-8")
    posts = re.findall(r"```x-post\r?\n(.*?)\r?\n```", raw, flags=re.S)
    if len(posts) < 6:
        raise SystemExit(f"Expected >= 6 x-post blocks (1 single + 5 thread), found {len(posts)}")

    errors = [e for idx, body in enumerate(posts, 1) for e in _validate_post(idx, body.strip())]
    if "npx skills add TimothyVang/xqc-prompting" not in raw:
        errors.append("Missing install command 'npx skills add TimothyVang/xqc-prompting'.")
    if "XQC-Prompting-Short.mp4" not in raw:
        errors.append("Missing reference to Short video attachment XQC-Prompting-Short.mp4.")

    if errors:
        for e in errors:
            print("FAIL:", e, file=sys.stderr)
        return 1

    print(f"OK: verified {len(posts)} X posts (lengths: {[x_char_len(p) for p in posts]}), Timothy voice rules, install CTA, and Short attachment.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
