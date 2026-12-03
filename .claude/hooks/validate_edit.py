"""PreToolUse hook for Edit/Write: block writes to secrets and to the guardrails themselves.
Claude Code sends the tool call as JSON on stdin; exit code 2 blocks it and stderr is shown to Claude."""
import json, re, sys

PROTECTED = [r"(^|/)\.env(\..*)?$", r"(^|/)secrets/", r"(^|/)\.claude/(settings(\.local)?\.json|hooks/)", r"\.(pem|key)$", r"(^|/)id_(rsa|ed25519)"]
SECRET_IN_CONTENT = re.compile(r"(AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY)")

def main():
    call = json.load(sys.stdin)
    ti = call.get("tool_input", {})
    path = ti.get("file_path", "")
    for pat in PROTECTED:
        if re.search(pat, path):
            print(f"Blocked: {path} is protected by the security policy (CLAUDE.md).", file=sys.stderr); return 2
    content = ti.get("content", "") + ti.get("new_string", "") + "".join(e.get("new_string", "") for e in ti.get("edits", []))
    if SECRET_IN_CONTENT.search(content):
        print("Blocked: the edit appears to contain a credential. Use an environment variable instead.", file=sys.stderr); return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
