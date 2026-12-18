"""Triage an alert with Groq, optionally grounded in Hindsight memories."""
import os

import requests

import memory

SYSTEM = """You are an on-call incident assistant. Give: likely cause, first 3 checks,
and the fix. Under 200 words. If past memories are given, cite what happened before,
prefer fixes that worked, and warn against fixes that failed. If none are relevant,
say so. Never invent past incidents. Only use memories about the same service
or the same failure; ignore all others."""


def triage(alert, use_memory=True):
    memories = memory.recall(alert) if use_memory else []
    prompt = f"Alert:\n{alert}"
    if memories:
        prompt += "\n\nPast memories:\n" + "\n".join(f"- {m}" for m in memories)
    else:
        prompt += "\n\nYou have no incident history. Do not mention past or previous incidents."
    r = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
        json={"model": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
              "messages": [{"role": "system", "content": SYSTEM},
                           {"role": "user", "content": prompt}]},
        timeout=60)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"], memories
