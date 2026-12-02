#!/usr/bin/env python3
"""Checks that the Claude Code hook counts every deed of the quest: plays a session's events to it
in a throwaway home and reads the ledger back. Run: python3 tools/test-hook.py"""
import json, os, subprocess, sys, tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "integrations", "claude-code", "middle-earth-activity.py")
home = tempfile.mkdtemp(prefix="middle-earth-hook-")
state = os.path.join(home, ".local", "state", "middle-earth")


def send(name, tool=None, command=None, term="tA", **more):
    ev = {"hook_event_name": name, **more}
    if tool:
        ev["tool_name"] = tool
        ev["tool_input"] = {"command": command} if command is not None else {}
    subprocess.run([sys.executable, HOOK], input=json.dumps(ev), text=True, check=True, capture_output=True,
                   env={**os.environ, "HOME": home, "HC_TERMINAL_ID": term})


def bash(command, ok=True, term="tA"):
    send("PreToolUse", "Bash", command, term)
    send("PostToolUse" if ok else "PostToolUseFailure", "Bash", command, term)


def ledger(term="tA"):
    with open(os.path.join(state, "quete.json")) as f:
        return json.load(f).get(term, {})


def activity(term="tA"):
    with open(os.path.join(state, f"{term}.json")) as f:
        return json.load(f)


failed = 0


def check(what, got, want):
    global failed
    ok = got == want
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {what}: {got}" + ("" if ok else f" (expected {want})"))


send("SessionStart")
send("UserPromptSubmit")
check("a task taken up", ledger().get("taches"), 1)

send("PreToolUse", "Edit")
send("PostToolUse", "Edit")
send("PostToolUse", "Write")
bash("ls -la")
check("blows: two edits and a command", ledger().get("coups"), 3)
check("edits among them", ledger().get("edits"), 2)
check("commands among them", ledger().get("cmds"), 1)
check("blows of the task, in the activity file", activity().get("coups"), 3)
check("blows on the foe, in the activity file: the edits alone", activity().get("frappes"), 2)

bash("ls nowhere", ok=False)
check("a failed command is no blow", ledger().get("coups"), 3)

# commits: plain, in a chain, behind rtk, with -C, with a message that speaks of pushing
bash('git commit -m "one"')
bash('cd ~/x && git add a.js && git commit -q -m "Fix the hero\'s sheet"')
bash('cd ~/x && rtk git add a.js && rtk git commit -q -m "two\n\nlines"')
bash("git -C /tmp/r commit --amend --no-edit")
bash('git commit -m "we will git push later"')
check("commits", ledger().get("commits"), 5)
check("a message that says git push is no push", ledger().get("pushs"), None)

# pushes: plain, in a chain and a pipe, behind rtk, with a variable in front
bash("git push")
bash("cd ~/x && git push origin main 2>&1 | tail -1; git ls-remote origin main")
bash("cd ~/x && rtk git push origin main 2>&1 | tail -1")
bash("GIT_TRACE=1 git -C /tmp/r push --force-with-lease")
bash("rtk proxy git push")
check("pushes", ledger().get("pushs"), 5)
check("the last push, in the activity file", bool(activity().get("pushT")), True)

# not pushes: the word in an echo, a heredoc, another tool
bash('echo "git push"')
bash("cat <<'EOF'\ngit push\ngit commit\nEOF")
bash("gh pr view 12 --json title")
check("words are not deeds: pushes", ledger().get("pushs"), 5)
check("words are not deeds: commits", ledger().get("commits"), 5)

# test runs: passing, behind rtk, failing
bash("pnpm test")
bash("cd app && rtk pnpm run test -- --run")
bash("npx vitest run src/a.test.ts")
bash("pytest -q")
bash("python3 -m pytest -q tests")
bash("pnpm --filter capcommun test")
bash("pnpm exec vitest run")
bash("pnpm test:unit")
bash("make test")
bash("node --test tools/")
bash("cd repo && python3 tools/test-hook.py | grep -v ok; node tools/test-quete.mjs")
check("passing test runs", ledger().get("essais"), 11)
bash("pnpm install && ls test")
bash("cat vitest.config.ts")
bash("python3 tools/gestes.py")
check("a folder or a file named test is no test run", ledger().get("essais"), 11)
bash("pnpm test", ok=False)
check("a failing test run", ledger().get("echecs"), 1)
check("the last test run, in the activity file", activity().get("essai", {}).get("ok"), False)

# a commit and a push in one command are one of each
bash("git commit -qm x && git push")
check("commit and push in one command: commits", ledger().get("commits"), 6)
check("commit and push in one command: pushes", ledger().get("pushs"), 6)

# a second task starts the task's blows again, not the ledger's
before = ledger().get("coups")
send("UserPromptSubmit")
check("a second task", ledger().get("taches"), 2)
check("the task's blows start again", activity().get("coups"), 0)
check("the ledger's do not", ledger().get("coups"), before)
check("nor the blows on the foe, which follow the ledger's edits", activity().get("frappes"), ledger().get("edits"))
send("SessionEnd")
send("SessionStart")
send("PostToolUse", "Edit")
check("a new session in the terminal takes them up from the ledger", activity().get("frappes"), ledger().get("edits"))

# another terminal has its own counts
bash("git push", term="tB")
check("another terminal's push", ledger("tB").get("pushs"), 1)
check("and not the first one's", ledger().get("pushs"), 6)

# a subagent has a file of its own (its companion's on the map), and its deeds are its terminal's
send("UserPromptSubmit")
send("PreToolUse", "Edit")
send("SubagentStart", agent_id="sub-1")
check("a subagent sent", (activity().get("subs"), list(activity().get("agents", {}))), (1, ["sub-1"]))
check("its file", activity("tA~sub-1").get("act"), "pense")
send("PreToolUse", "Read", agent_id="sub-1")
check("it reads", activity("tA~sub-1").get("act"), "eclaire")
check("the hero goes on with its own work", activity().get("act"), "code")
send("PostToolUse", "Bash", "git push", agent_id="sub-1")
check("its blows are its own", (activity("tA~sub-1").get("coups"), activity().get("coups")), (1, 0))
check("its push counts for the terminal", ledger().get("pushs"), 7)
send("SubagentStop", agent_id="sub-1")
check("back from it", (activity().get("subs"), os.path.exists(os.path.join(state, "tA~sub-1.json"))), (0, False))

# one sent in the background outlives its parent's turn
send("SubagentStart", agent_id="sub-2")
send("SubagentStart", agent_id="sub-3")
send("Stop")
check("the turn over, two still work", activity().get("subs"), 2)
check("so does the hero", activity().get("act"), "code")
send("PreToolUse", "Bash", "ls", agent_id="sub-2")
check("each at its own work", (activity("tA~sub-2").get("act"), activity("tA~sub-3").get("act")), ("commande", "pense"))
send("SubagentStop", agent_id="sub-2")
check("one back, the other works on", activity().get("subs"), 1)
send("SubagentStop")
check("the last one back (no id given): the hero's turn is over", (activity().get("subs"), activity().get("act")), (0, "fini"))
send("SubagentStart", agent_id="sub-4")
send("SessionEnd")
check("a session's end takes its subagents' files too", os.path.exists(os.path.join(state, "tA~sub-4.json")), False)

print("\n" + ("all good" if not failed else f"{failed} failed"))
sys.exit(1 if failed else 0)
