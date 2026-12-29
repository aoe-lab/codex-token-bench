#!/usr/bin/env python3
"""Stands in for the codex binary in `bench.py dry-run`: same output shape, no model."""
import json
import sys

if "--version" in sys.argv:
    print("fake-codex 0")
    sys.exit(0)
prompt = sys.stdin.read()
print(json.dumps({"type": "thread.started", "thread_id": "fake"}))
print(json.dumps({"type": "item.completed", "item": {"id": "1", "type": "agent_message", "text": "Nothing done."}}))
print(json.dumps({"type": "turn.completed", "usage": {
    "input_tokens": 1000 + len(prompt), "cached_input_tokens": 600,
    "output_tokens": 50, "reasoning_output_tokens": 10}}))
