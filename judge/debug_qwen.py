import json
import judge_qwen_hf as J
from judge_rule import build_view
from prompts import build_messages

samples = [json.loads(l) for l in open("eval_set.jsonl", encoding="utf-8")]
s = [x for x in samples if x["variant"] == "missing"][0]
view = build_view(s, "with_position")
msgs = build_messages(view, "with_position")
print("=== PROMPT(user) 앞부분 ===")
print(msgs[-1]["content"][:600])
J._load()
raw = J._gen(msgs)
print("\n=== RAW OUTPUT (repr) ===")
print(repr(raw[:1500]))
print("\n=== gt_issues ===", s["gt_issues"])
print("=== parsed ===", J._parse(raw, {v["id"] for v in view}))
