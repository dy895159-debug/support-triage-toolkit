#!/usr/bin/env python3
"""IVR call-flow SIMULATOR (learning lab — not NICE CXone / Genesys).

Walks a caller through a small phone-menu tree in the terminal, logs the path
taken, summarises it like a contact-center interaction record, and can print
the same flow as a Mermaid flowchart. Exists to show the *concepts* behind
IVR/contact-center work (menus, routing, queue handoff, DTMF choices, logging)
which are transferable to learning a real CCaaS platform later.

Usage:
  python python/ivr_simulator.py                 # interactive
  python python/ivr_simulator.py --demo 1,2,4    # scripted path (for tests/screenshots)
  python python/ivr_simulator.py --mermaid       # print flowchart only
"""
import argparse, sys

# Tree: key -> (prompt, {choice: (label, next_key or None)})
TREE = {
    "root": ("Thanks for calling the simulated service desk. Press:", {
        "1": ("Account sign-in help", "account"),
        "2": ("Billing / account questions", "billing"),
        "3": ("Technical problem with a device or app", "tech")}),
    "account": ("Account help. Press:", {
        "1": ("Password / MFA reset guidance", "end_mfa"),
        "2": ("Unlock or access-review question", "end_handoff")}),
    "billing": ("Billing. Press:", {
        "1": ("Explain a charge", "end_handoff"),
        "2": ("Update payment method (agent required)", "end_handoff")}),
    "tech": ("Technical help. Press:", {
        "1": ("Website or app not working", "end_runbook1"),
        "2": ("Slow device / cannot connect", "end_runbook3")}),
}
ENDINGS = {
    "end_mfa": "Simulated outcome: MFA re-enrollment steps sent. Contact-center note logged: 'self-service path completed'.",
    "end_handoff": "Simulated outcome: warm transfer to a (simulated) live agent with the menu path attached — agents should never re-ask what the IVR already collected.",
    "end_runbook1": "Simulated outcome: ticket INC created from Runbook 01 (website down). Priority P1 because service is down.",
    "end_runbook3": "Simulated outcome: ticket created; customer advised to run the triage script and keep the report for the agent.",
}

def run_path(choices, input_fn=input, print_fn=print):
    """Walk the tree. Returns (visited_keys, choices_taken, ending_key)."""
    node, visited, taken = "root", [], []
    it = iter(choices)
    while node in TREE:
        prompt, options = TREE[node]
        print_fn(prompt)
        for k, (label, nxt) in options.items():
            print_fn(f"  {k} — {label}")
        try:
            choice = next(it) if choices is not None else input_fn("Enter choice: ").strip()
        except StopIteration:
            choice = ""
        if choice not in options:
            visited.append(node)
            print_fn("Option not recognised — in a real IVR this prompt would repeat (with a max-retry limit), then offer an agent.")
            return visited, taken, "end_handoff"
        taken.append(choice)
        visited.append(node)
        node = options[choice][1]
        print_fn(f"You chose: {options[choice][0]}\n")
    print_fn(ENDINGS.get(node, ENDINGS["end_handoff"]))
    print_fn(f"Interaction log — path: {' -> '.join(visited + [node])} | DTMF: {','.join(taken) or '(none)'}")
    return visited, taken, node

def mermaid():
    lines = ["flowchart TD", "  R[Caller reaches IVR] --> M{Main menu}"]
    mapping = {"account":"Account menu","billing":"Billing menu","tech":"Tech help menu",
               "end_mfa":"MFA guidance (self-service)","end_handoff":"Agent handoff + path note",
               "end_runbook1":"Create P1 ticket (Runbook 01)","end_runbook3":"Create ticket (Runbook 03)"}
    for k, v in mapping.items():
        lines.append(f"  {k}[{v}]")
    lines += ["  M -->|1| account","  M -->|2| billing","  M -->|3| tech",
              "  account -->|1| end_mfa","  account -->|2| end_handoff",
              "  billing -->|1 or 2| end_handoff","  tech -->|1| end_runbook1","  tech -->|2| end_runbook3"]
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--demo", help="Comma-separated DTMF choices, e.g. 1,1")
    ap.add_argument("--mermaid", action="store_true", help="Print the Mermaid flowchart and exit")
    a = ap.parse_args(argv)
    if a.mermaid:
        print(mermaid()); return 0
    choices = [c.strip() for c in a.demo.split(",") if c.strip()] if a.demo else None
    run_path(choices)
    return 0

if __name__ == "__main__":
    sys.exit(main())
