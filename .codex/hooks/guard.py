"""Best-effort protection against accidental secret access or publication."""
import json
import re
import sys

ENV = re.compile(r"(?i)(?<![\w.-])(?:\.env(?:[.\w-]+)?|\.envrc(?:[.\w-]+)?|[\w.-]+\.env(?:[.\w-]+)?)(?![\w.-])")
GIT_WRITE = re.compile(r"\bgit(?:[.]exe)?\b[^;\n|&]*\b(?:push|send-pack)\b", re.I)
GH_WRITE = re.compile(r"\bgh(?:[.]exe)?\b[^;\n|&]*\b(?:api|pr|release|workflow|repo|issue)\b", re.I)
MUTATION = re.compile(r"(?:^|_)(?:push|create|update|delete|merge|publish|dispatch|upload|add|put|write)(?:_|$)", re.I)

def block(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}))

def main():
    try:
        data = json.load(sys.stdin)
        if not isinstance(data, dict) or not isinstance(data.get("tool_name"), str):
            raise ValueError("Invalid hook payload")
        tool = data["tool_name"].lower()
        payload = json.dumps(data.get("tool_input", {}), ensure_ascii=False)
    except (ValueError, TypeError):
        block("Invalid hook input. Do not proceed.")
        return
    if any(m.group() != ".env.example" for m in ENV.finditer(payload)):
        block("Real dotenv references are blocked. Use only the tracked example.")
    elif GIT_WRITE.search(payload) or GH_WRITE.search(payload) or (
        tool.startswith("mcp__") and "github" in tool and MUTATION.search(tool)
    ):
        block("GitHub writes require separate owner-approved publication.")

if __name__ == "__main__":
    main()
