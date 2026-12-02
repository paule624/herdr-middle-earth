#!/usr/bin/env python3
"""Middle-earth (Herdr layout): what each Claude Code agent is doing, for the map.
Adapted from World of Codecraft's wocc-activity.py (MIT, Kevin Pardo).

Claude Code hook (async, never blocks). Writes ~/.local/state/middle-earth/<HC_TERMINAL_ID>.json, read by
~/.config/herdr-app/mods/middle-earth/core/activite.js to pick the hero's scene while Herdr says "working".

  act      pense (thinking) | eclaire (reading/searching) | code (editing) | commande (bash)
           | test (running tests) | web (web search/fetch) | medite (compacting) | fini (turn over)
  outil    last tool name          t      last event (ms)       depuis  when act started (ms)
  coups    successful edits and commands this task (each one a blow of the hero's gesture)
  frappes  successful edits since the terminal first worked, as the ledger counts them: each one a
           blow on the foe, which falls on the map when the ledger's count of foes rises
  err      consecutive tool failures, errT the last one (ms)
  subs     running subagents       tache  prompt counter (seeds the creature drawn for the task)
  agents   the running subagents, id -> start (ms): a background one outlives its parent's turn
  repos    true once the main agent's turn is over (its subagents may still work)
  errTache tool failures this task (3+ = the next creature is a boss)
  essai    last test run {ok, t} (act "test" while it runs)   commitT / pushT  last git commit / push (ms)

It also keeps the quest's ledger, ~/.local/state/middle-earth/quete.json (read by core/quete.js): per
terminal, how many deeds were done since it first worked (coups, and among them edits and cmds,
taches, essais, echecs, commits, pushs) and t, the last one (ms). The counts only ever grow, so the heroes gain experience whatever
layout Herdr shows, and the map credits what is new when it is next on screen. An entry untouched
for 30 days is dropped.

Each running subagent has a file of its own, <HC_TERMINAL_ID>~<agent id>.json, with the same act,
outil, coups, err, essai... for its own work: the map sends a companion to help the hero, who does that.
Its deeds are its terminal's (the ledger), and the hero's turn is over only when the last one is done.

Outside Herdr (no HC_TERMINAL_ID) it does nothing.
"""
import fcntl, glob, json, os, re, sys, time

term = os.environ.get("HC_TERMINAL_ID")
if not term:
    sys.exit(0)
try:
    ev = json.load(sys.stdin)
except Exception:
    sys.exit(0)
# tell Claude Code not to wait for us (async hook response), then do the work
print('{"async": true}', flush=True)

DIR = os.path.expanduser("~/.local/state/middle-earth")
os.makedirs(DIR, exist_ok=True)
path = os.path.join(DIR, f"{term}.json")
name = ev.get("hook_event_name", "")
tool = ev.get("tool_name") or ""
sub = bool(ev.get("agent_id"))
now = int(time.time() * 1000)
cmd = str((ev.get("tool_input") or {}).get("command") or "") if tool == "Bash" else ""
# drop heredoc bodies and quoted strings: only the commands themselves count
cmd = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n.*?\n\s*\1\b", " ", cmd, flags=re.S)
cmd = re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", "''", cmd)
# only real commands: at the start of the command line or after ; & | ( (not inside quoted text or heredocs),
# behind variables and the wrappers a command may be run through (rtk rewrites `git push` to `rtk git push`)
AT = r"(?:^|[;&|(]\s*)(?:\w+=\S+\s+)*(?:(?:rtk|sudo|command|exec|time|nice|nohup|env)\s+(?:proxy\s+)?(?:-\S+\s+)*(?:\w+=\S+\s+)*)*"
# a test script of the package manager (with its flags: `pnpm --filter app test`), or a test runner, itself or through one
VIA = r"(?:(?:npx|bunx|(?:bun|npm|pnpm|yarn)(?:\s+(?:exec|dlx|run|x))?|python3?\s+-m)\s+(?:--?\S+(?:\s+[^-\s]\S*)?\s+)*)?"
TEST = re.compile(AT + r"((bun|npm|pnpm|yarn)\s+(--?\S+(\s+[^-\s]\S*)?\s+)*(run\s+)?test|" + VIA
                  + r"(vitest|jest|pytest|playwright\s+test|rspec|phpunit)|cargo\s+test|go\s+test|mix\s+test|deno\s+test|make\s+(test|check)|node\s+--test"
                  + r"|(python3?|node|bun|deno\s+run|sh|bash)\s+(\S*/)?tests?[-_.][\w.-]*\.(py|m?js|ts|sh))\b", re.M)
COMMIT = re.compile(AT + r"git\s+(-C\s+\S+\s+)?commit\b", re.M)
PUSH = re.compile(AT + r"git\s+(-C\s+\S+\s+)?push\b", re.M)

READ = {"Read", "Grep", "Glob", "LS", "NotebookRead", "LSP", "ToolSearch"}
EDIT = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
WEB = {"WebSearch", "WebFetch"}


def kind(t):
    if t in EDIT:
        return "code"
    if t in READ:
        return "eclaire"
    if t == "Bash":
        return "test" if TEST.search(cmd) else "commande"
    if t in WEB or (t.startswith("mcp__") and any(k in t for k in ("search", "fetch", "scrape", "exa", "firecrawl", "context7", "docs"))):
        return "web"
    return None  # Agent, TodoWrite, Skill, AskUserQuestion...: keep the current scene


if name == "SessionEnd":
    for f in [path] + glob.glob(os.path.join(DIR, f"{glob.escape(term)}~*.json")):   # and its subagents'
        try:
            os.remove(f)
        except OSError:
            pass
    sys.exit(0)

with open(os.path.join(DIR, ".lock"), "w") as lk:
    fcntl.flock(lk, fcntl.LOCK_EX)
    try:
        with open(path) as f:
            s = json.load(f)
    except Exception:
        s = {}
    s.setdefault("tache", 0)
    agents = s.setdefault("agents", {})
    # a subagent has a file of its own, <terminal>~<id>.json, which the map reads for the companion
    # that comes to help (its scene, its blows); its deeds are its terminal's
    own = lambda i: os.path.join(DIR, f"{term}~{i}.json")
    for k in [k for k, v in agents.items() if now - v > 2 * 3600_000]:
        del agents[k]               # a subagent whose end never came
        try:
            os.remove(own(k))
        except OSError:
            pass
    if "frappes" not in s:  # start from the ledger's edits, so the map's foe and the count fall together
        try:
            with open(os.path.join(DIR, "quete.json")) as f:
                s["frappes"] = int(json.load(f).get(term, {}).get("edits", 0))
        except Exception:
            s["frappes"] = 0

    deeds = {}                      # what this event adds to the quest's ledger

    aid = str(ev.get("agent_id") or "")
    w = s                           # whose scene and blows this event moves: the agent's, or its subagent's
    if sub and name != "SubagentStop":
        if aid not in agents:
            agents[aid] = now       # its start was missed
        try:
            with open(own(aid)) as f:
                w = json.load(f)
        except Exception:
            w = {"tache": s["tache"] + len(agents), "coups": 0, "act": "pense", "depuis": now}

    def act(a):
        if w.get("act") != a:
            w["act"], w["depuis"] = a, now

    if name == "SubagentStart":
        if not aid:
            agents[f"?{now}"] = now  # one with no id: counted, no companion
    elif name == "SubagentStop":
        if aid not in agents and agents:
            aid = min(agents, key=agents.get)          # no id given: the oldest one
        agents.pop(aid, None)
        try:
            os.remove(own(aid))
        except OSError:
            pass
        if not agents and s.get("repos"):
            act("fini")                                # the last one done after its parent's turn
    elif name == "UserPromptSubmit":
        s.update(tache=s["tache"] + 1, coups=0, err=0, errTache=0, repos=False)
        deeds["taches"] = 1
        act("pense")
    elif name == "PreToolUse":
        k = kind(tool)
        if k:
            act(k)
        w["outil"] = tool
    elif name == "PostToolUse":
        if tool in EDIT or tool == "Bash":  # every successful edit or command is a blow on the creature
            w["coups"] = w.get("coups", 0) + 1
            deeds["coups"] = 1
            deeds["edits" if tool in EDIT else "cmds"] = 1   # which mastery it feeds: combat, or the trade
            if tool in EDIT:
                s["frappes"] += 1   # the terminal's: they follow the ledger's edits, a subagent's among them
        w["err"] = 0
        if TEST.search(cmd):
            w["essai"] = {"ok": True, "t": now}
            deeds["essais"] = 1
        if COMMIT.search(cmd):
            w["commitT"] = now
            deeds["commits"] = 1
        if PUSH.search(cmd):
            w["pushT"] = now
            deeds["pushs"] = 1
    elif name == "PostToolUseFailure":
        w["err"] = w.get("err", 0) + 1
        w["errTache"] = w.get("errTache", 0) + 1
        w["errT"] = now
        if TEST.search(cmd):
            w["essai"] = {"ok": False, "t": now}
            deeds["echecs"] = 1
    elif name == "PreCompact":
        act("medite")
    elif name == "SessionStart":
        if ev.get("source") == "compact":
            act("pense")
        else:
            for i in agents:
                try:
                    os.remove(own(i))
                except OSError:
                    pass
            agents.clear()
            s.update(err=0, coups=0, repos=True)
            act("fini")
    elif name == "Stop" and not sub:
        s["repos"] = True
        if not agents:
            act("fini")                                # else its subagents work on: so does the hero
    s["subs"] = len(agents)
    s["t"] = now
    for file, d in ((own(aid), w),) if w is not s else ():
        d["t"] = now
        with open(file + ".tmp", "w") as f:
            json.dump(d, f)
        os.replace(file + ".tmp", file)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(s, f)
    os.replace(tmp, path)

    if deeds or name == "SessionStart":
        ledger = os.path.join(DIR, "quete.json")
        try:
            with open(ledger) as f:
                book = json.load(f)
        except Exception:
            book = {}
        if deeds:
            e = book.setdefault(term, {})
            for k, n in deeds.items():
                e[k] = e.get(k, 0) + n
            e["t"] = now
        if name == "SessionStart":
            book = {k: e for k, e in book.items() if now - e.get("t", 0) < 30 * 86400 * 1000}
        with open(ledger + ".tmp", "w") as f:
            json.dump(book, f)
        os.replace(ledger + ".tmp", ledger)
