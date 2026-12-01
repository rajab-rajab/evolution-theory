"""Turn a Claude Code session transcript (.jsonl) into a plain-text Q&A file."""
import json
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)

turns = []  # list of [role, text]


def add(role, text):
    text = REMINDER.sub("", text).strip()
    if not text:
        return
    if turns and turns[-1][0] == role:
        turns[-1][1] += "\n\n" + text
    else:
        turns.append([role, text])


with open(src, encoding="utf-8") as f:
    for line in f:
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if rec.get("isSidechain") or rec.get("isMeta") or rec.get("isCompactSummary"):
            continue
        kind = rec.get("type")
        msg = rec.get("message") or {}
        content = msg.get("content")
        if kind == "user":
            if (rec.get("origin") or {}).get("kind") != "human":
                continue
            if isinstance(content, str):
                add("user", content)
            elif isinstance(content, list):
                for block in content:
                    if block.get("type") == "text":
                        add("user", block.get("text", ""))
        elif kind == "assistant" and isinstance(content, list):
            for block in content:
                if block.get("type") == "text":
                    add("assistant", block.get("text", ""))

rule = "=" * 78
with open(dst, "w", encoding="utf-8", newline="\r\n") as out:
    out.write("EVOLUTION THEORY - CONVERSATION WITH CLAUDE\n")
    out.write("From the origin of life to humans, plus a Python name-evolution program\n")
    out.write(rule + "\n\n")
    q = 0
    for role, text in turns:
        if role == "user":
            q += 1
            out.write(f"{rule}\nQUESTION {q}: {text}\n{rule}\n\n")
        else:
            out.write(text + "\n\n")

print(f"{q} questions written to {dst}")
