"""Pure-logic tests for ModerationAppeal normalization/equivalence/effects.

Extracts the helper functions from the contract source without importing
genlayer, so it runs anywhere: python3 tests/test_logic.py
"""
import ast
import json
import pathlib

src = pathlib.Path(__file__).parent.parent.joinpath("moderation_appeal.py").read_text()
tree = ast.parse(src)
wanted = {"_clamp_bps", "_normalize", "_band", "_equivalent", "_outcome_effect"}
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
consts = [n for n in tree.body if isinstance(n, ast.Assign)
          and getattr(n.targets[0], "id", "") in {"BPS_TOLERANCE", "DECISIONS"}]
ns = {"json": json}
exec(compile(ast.Module(body=consts + nodes, type_ignores=[]), "helpers", "exec"), ns)

normalize, equivalent, effect = ns["_normalize"], ns["_equivalent"], ns["_outcome_effect"]

# Normalization coerces garbage to escalate and keeps bps coherent.
assert normalize("not json")["decision"] == "escalate"
assert normalize({"decision": "OVERTURN", "violation_bps": 9000})["violation_bps"] == 4000
assert normalize({"decision": "uphold", "violation_bps": 100})["violation_bps"] == 6000
assert normalize({"decision": "escalate", "violation_bps": 0})["violation_bps"] == 4000
assert normalize({"decision": "overturn", "confidence": 250})["confidence"] == 100

# Equivalence: decision exact, bps within 1000, confidence same band.
a = normalize({"decision": "overturn", "violation_bps": 800, "confidence": 95})
b = normalize({"decision": "overturn", "violation_bps": 1700, "confidence": 88})
c = normalize({"decision": "overturn", "violation_bps": 800, "confidence": 60})
d = normalize({"decision": "uphold", "violation_bps": 800, "confidence": 95})
assert equivalent(a, b) and not equivalent(a, c) and not equivalent(a, d)

# Effects map to platform actions.
assert effect("overturn") == "restore_content_and_clear_strike"
assert effect("uphold") == "removal_stands"
assert effect("escalate") == "human_review_required"

print("all tests passed")

# --- platform binding (steward fix): only bound platform may respond ---
wanted2 = {"_norm_addr", "_can_respond"}
nodes2 = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted2]
exec(compile(ast.Module(body=nodes2, type_ignores=[]), "auth", "exec"), ns)
norm_addr, can_respond = ns["_norm_addr"], ns["_can_respond"]
PLAT = "0x2820D49142CCbBf28C69EB92697E149f2CDd1deF"
CREATOR = "0x0F9a9daf5BCe0E0159a2e30679E59436D441BdeD"
STRANGER = "0x000000000000000000000000000000000000dEaD"
rec = {"creator": CREATOR, "platform": norm_addr(PLAT), "status": "FILED"}
assert can_respond(rec, PLAT)            # bound platform, any case
assert can_respond(rec, PLAT.lower())
assert not can_respond(rec, STRANGER)    # stranger cannot block platform
assert not can_respond(rec, CREATOR)     # creator cannot answer as platform
try:
    norm_addr("0x123"); raise SystemExit("bad address accepted")
except AssertionError:
    pass
print("platform-binding tests passed")
