# RecallOps

**An incident response agent that remembers what fixed it last time.**

Built by team **Codenova**: Pusuluri Kanishka, Thudi Manvitha, Kethavath Vaishnavi, Madavedi Vushanjali, Mareedu Jashwika.

![Architecture](architecture.png)

## The problem

When production breaks, the on-call engineer is often facing an incident that has happened before. The fix, and the fixes that failed, live in old tickets, chat threads and people's heads. A stateless AI assistant gives generic advice every time.

## What RecallOps does

1. An engineer pastes an alert, either in the web app or in a [Band](https://www.band.ai) room.
2. RecallOps recalls related past incidents from [Hindsight](https://github.com/vectorize-io/hindsight) memory.
3. An LLM (Groq) writes the likely cause, three checks and a fix. It prefers fixes that worked and warns about fixes that failed.
4. After the incident, the engineer records the cause, the fix and whether it worked. That outcome is stored in memory, so the next answer improves.

The web app shows two answers side by side, **without memory** and **with Hindsight memory**, so the difference is visible.

## How Hindsight memory is used

All memory access is in [`memory.py`](memory.py).

| Operation | Where | What it does |
|---|---|---|
| **retain** | `memory.retain()`, used by `seed.py` and the "Save to memory" form | Stores each incident and the outcome of each fix (worked or failed) |
| **recall** | `memory.recall()`, used by `agent.triage()` | Finds related past incidents for every new alert |
| **reflect** | `memory.patterns()`, used by the "Find patterns" tab | Reasons across all incidents, for example which fixes keep failing |

The bank is created with a retain mission that tells Hindsight to extract service names, symptoms, root causes, fixes and whether each fix worked.

**Before and after:** with no history, the agent gives generic troubleshooting. After one saved incident, it names the specific cause and the fix that worked. It also warns against fixes that failed before.

## How Band is used

[`band_agent.py`](band_agent.py) registers RecallOps as a remote agent on Band. Mention it in a room with an alert and it replies with its memory-based triage, including how many Hindsight memories it used.

## Run it

You need Python 3.10 or newer, a [Hindsight Cloud](https://ui.hindsight.vectorize.io) API key, a [Groq](https://groq.com) API key and a [Band](https://app.band.ai) agent.

```
pip install -r requirements.txt
copy .env.example .env      # on Mac/Linux: cp .env.example .env
```

Fill in `.env`:

```
HINDSIGHT_API_KEY=
HINDSIGHT_URL=https://api.hindsight.vectorize.io
GROQ_API_KEY=
BAND_API_KEY=
BAND_AGENT_ID=
```

Then:

```
python seed.py                       # loads sample incidents (run once)
python -m streamlit run app.py       # web app
python band_agent.py                 # Band bridge (optional, keep running)
```

## Demo

1. Alert: `checkout-api is returning 503 errors after today's deploy`. The memory column cites the earlier connection-pool incident and the rollback that worked.
2. Alert: `email-service is not sending any emails`. Save the cause and fix with **Save to memory**, wait about a minute, and run it again.
3. Open **Find patterns** and ask which fixes keep failing.

## Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit web app |
| `agent.py` | Builds the prompt and calls Groq |
| `memory.py` | Hindsight retain, recall and reflect |
| `band_agent.py` | Connects the agent to a Band room |
| `seed.py` | Loads sample incident history |

## Limitations

- The four starting incidents are **synthetic sample data**, not from a real company.
- Hindsight needs about a minute to process a newly saved incident before it is recalled.
- Recall can pull in loosely related incidents, so answers should be checked by an engineer.
- There is no login or per-team separation of memory yet. All incidents go into one bank.
