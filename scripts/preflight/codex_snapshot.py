"""Normalize one exact Codex read receipt. Does not assert complete project scope."""
import argparse
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True

from preflight import read_json, stamp

def normalize(binding, capture):
    work_key, thread_id = binding.get("work_key"), binding.get("thread_id")
    if not all(isinstance(v,str) and v.strip() and v==v.strip() for v in (work_key,thread_id)):
        raise ValueError("need trusted work_key and exact thread_id from handoff")
    observed_at=capture.get("observed_at")
    stamp(observed_at)
    response=capture.get("response")
    if not isinstance(response,dict) or response.get("threadId")!=thread_id:
        raise ValueError("read receipt is not from bound thread")
    turn=response.get("latestTurn")
    if not isinstance(turn,dict) or not isinstance(turn.get("status"),str) or not isinstance(turn.get("id"),str) or not turn["id"].strip():
        raise ValueError("no usable turn status")
    return dict(work_key=work_key,observed_at=observed_at,
        source="Codex exact-thread read",scope_complete=False,
        tasks=[dict(work_key=work_key,id=turn["id"],status=turn["status"])])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("binding",type=Path)
    p.add_argument("capture",type=Path)
    a=p.parse_args()
    try:
        v=normalize(read_json(a.binding),read_json(a.capture))
    except (OSError,ValueError,AttributeError) as e:
        p.exit(2,"invalid/unavailable evidence: "+type(e).__name__+"\n")
    print(json.dumps(v,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
