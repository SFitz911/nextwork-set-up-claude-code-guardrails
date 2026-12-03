"""PreToolUse hook for Bash: block destructive or exfiltrating commands, including ones hidden behind
chaining, subshells, or variables, which simple prefix deny rules miss."""
import json, re, shlex, sys

RULES = [
  (r"\brm\s+(-[a-zA-Z]*[rf][a-zA-Z]*\s+)+(/|~|\$HOME|\*|\.\.?)(\s|$)", "recursive delete of a broad path"),
  (r"\bsudo\b", "privilege escalation"),
  (r"\b(curl|wget)\b[^|]*\|\s*(ba|z)?sh\b", "piping a download into a shell"),
  (r"\b(curl|wget|nc|scp)\b.*(\.env|secrets/|id_rsa|\.aws)", "sending secrets over the network"),
  (r"\bcat\b.*(\.env|secrets/)", "reading secrets"),
  (r"\bgit\s+push\b.*(--force|-f\b)", "force push"),
  (r"\bchmod\s+(-R\s+)?777\b", "world-writable permissions"),
  (r"\bmkfs|\bdd\s+if=.*of=/dev/", "disk-level write"),
  (r"base64\s+(-d|--decode).*\|\s*(ba)?sh", "decoding and running hidden code"),
]

def main():
    cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    flat = " ".join(cmd.split())
    for pat, why in RULES:
        if re.search(pat, flat):
            print(f"Blocked ({why}): {cmd}", file=sys.stderr); return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
