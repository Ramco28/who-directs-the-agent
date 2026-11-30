import re
AGENT_NAMES = r"claude|copilot|cursor|codex|gemini|devin|aider|windsurf|opencode|jules|kiro|chatgpt|openai|\bgpt|qwen|\bcline\b|codegen|augment|junie|kilo ?code|\bamp\b|claude-flow"
AGENT_RE = re.compile(AGENT_NAMES, re.I)
TRAILER_RE = re.compile(r"(?im)^\s*co-authored-by:\s*([^\n<]*)")
GEN_RE = re.compile(r"(?i)generated (?:with|by)[^\n]{0,60}")
def label(message, login, atype):
    """Return 'agent', 'bot', 'human', or 'unknown' for one commit."""
    if message is None or (isinstance(message,float)) :
        return "unknown"
    login = login if isinstance(login,str) else ""
    atype = atype if isinstance(atype,str) else ""
    is_bot = atype == "Bot" or login.endswith("[bot]")
    if AGENT_RE.search(login) and (is_bot or login.lower() in {"copilot","cursoragent","claude"}):
        return "agent"
    for name in TRAILER_RE.findall(message):
        if AGENT_RE.search(name):
            return "agent"
    for g in GEN_RE.findall(message):
        if AGENT_RE.search(g):
            return "agent"
    if is_bot:
        return "bot"
    return "human"
FIX_RE = re.compile(r"(?i)\b(fix|fixes|fixed|fixing|bug|bugs|bugfix|revert|reverts|reverted|correct|corrects|corrected|correction)\b")
