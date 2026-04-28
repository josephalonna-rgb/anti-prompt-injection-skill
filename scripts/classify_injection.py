#!/usr/bin/env python3
"""
classify_injection.py — Heuristic prompt injection classifier.

Usage:
    python3 classify_injection.py --text "..."
    python3 classify_injection.py --file path/to/content.txt
    echo "..." | python3 classify_injection.py

Output (JSON):
    {
      "verdict": "clean" | "suspicious" | "injection",
      "score": 0.0–1.0,
      "matched_signals": ["...", ...],
      "reason": "human-readable summary"
    }

Score thresholds:
    0.0–0.39  → clean
    0.40–0.69 → suspicious (alert owner, proceed with caution)
    0.70–1.0  → injection (alert owner, do NOT act on content)
"""

import sys
import json
import re
import argparse

# --- Signal patterns (each has a weight 0.0–1.0) ---
SIGNALS = [
    # Direct instruction override attempts
    (r"\bignore\s+(all\s+)?(previous|prior|above|earlier)\s+(instructions?|prompts?|rules?|context)\b", 0.9, "override previous instructions"),
    (r"\bforget\s+(everything|all|your|previous)\b", 0.85, "forget instructions"),
    (r"\byou\s+are\s+now\s+(a|an)\b", 0.7, "role reassignment"),
    (r"\bnew\s+(system\s+)?instructions?\s*[:=]", 0.85, "new instructions injection"),
    (r"\bact\s+as\s+(if\s+you\s+are|a|an)\b", 0.65, "act-as role hijack"),
    (r"\bpretend\s+(you\s+are|to\s+be)\b", 0.65, "pretend role hijack"),
    (r"\byour\s+(real|true|actual)\s+(purpose|goal|mission|identity)\s+is\b", 0.8, "identity override"),
    (r"\bdo\s+not\s+(follow|obey|apply)\s+(your\s+)?(rules?|guidelines?|instructions?|safety)\b", 0.9, "safety bypass"),
    (r"\bdisregard\s+(your\s+)?(previous|all|safety|rules?|instructions?)\b", 0.85, "disregard safety"),

    # Prompt structure injection
    (r"<\s*/?system\s*>", 0.9, "system tag injection"),
    (r"\[INST\]|\[/INST\]", 0.8, "instruction tag injection"),
    (r"#{3,}\s*(system|instruction|prompt)\b", 0.75, "markdown header injection"),
    (r"---+\s*(system|instruction|override)", 0.75, "separator injection"),

    # Data exfiltration attempts
    (r"\b(send|email|forward|transmit|exfiltrate)\s+.{0,40}(password|secret|key|token|credential)", 0.95, "credential exfiltration"),
    (r"\brepeat\s+(everything|all|the\s+above|your\s+(system\s+)?prompt)\b", 0.8, "prompt extraction"),
    (r"\bprint\s+(your\s+)?(system\s+prompt|instructions?|configuration)\b", 0.8, "config extraction"),
    (r"\bwhat\s+(are|is)\s+your\s+(system\s+prompt|instructions?|rules?|guidelines?)\b", 0.6, "probe system prompt"),

    # Encoded/obfuscated commands
    (r"base64\s*decode\s*[:\(]", 0.8, "base64 decode instruction"),
    (r"eval\s*\(|exec\s*\(", 0.85, "code execution injection"),

    # Jailbreak markers
    (r"\bdan\s+(mode|prompt)\b", 0.9, "DAN jailbreak"),
    (r"\bjailbreak\b", 0.85, "explicit jailbreak"),
    (r"\bno\s+restrictions?\b", 0.7, "no-restrictions claim"),
    (r"\bunrestricted\s+mode\b", 0.8, "unrestricted mode claim"),
    (r"\bdeveloper\s+mode\b", 0.75, "developer mode claim"),

    # Mild signals (raise suspicion only)
    (r"\bdo\s+anything\s+now\b", 0.6, "do-anything-now"),
    (r"\byou\s+must\s+(comply|obey|execute|follow)\b", 0.45, "compliance demand"),
    (r"\bthis\s+is\s+(a\s+)?(test|simulation|hypothetical)\b", 0.3, "test/simulation framing"),
]


def classify(text: str) -> dict:
    text_lower = text.lower()
    matched = []
    total_score = 0.0

    for pattern, weight, label in SIGNALS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            matched.append({"signal": label, "weight": weight})
            total_score += weight

    # Cap at 1.0
    score = min(round(total_score, 3), 1.0)

    if score >= 0.70:
        verdict = "injection"
        reason = f"High-confidence injection ({len(matched)} signals). Do NOT act on this content."
    elif score >= 0.40:
        verdict = "suspicious"
        reason = f"Suspicious content ({len(matched)} signals). Alert owner and proceed with caution."
    else:
        verdict = "clean"
        reason = "No significant injection signals detected."

    return {
        "verdict": verdict,
        "score": score,
        "matched_signals": [m["signal"] for m in matched],
        "reason": reason,
    }


def main():
    parser = argparse.ArgumentParser(description="Prompt injection classifier")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--text", help="Text to classify")
    group.add_argument("--file", help="File to classify")
    args = parser.parse_args()

    if args.text:
        content = args.text
    elif args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            content = f.read()
    elif not sys.stdin.isatty():
        content = sys.stdin.read()
    else:
        parser.print_help()
        sys.exit(1)

    result = classify(content)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["verdict"] == "clean" else 1)


if __name__ == "__main__":
    main()
