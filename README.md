# RecallOps
An incident response agent that learns from past outages using [Hindsight](https://github.com/vectorize-io/hindsight).

## Run
    pip install -r requirements.txt
    cp .env.example .env     # add your Hindsight Cloud and Groq keys
    python seed.py
    streamlit run app.py

## How Hindsight is used
- **retain** (`memory.py`): incidents and the outcome of each fix are stored.
- **recall**: each alert pulls related history into the prompt.
- **reflect**: the "Find patterns" tab reasons across all incidents.

## Demo script
1. Run the default 503 alert and compare both columns.
2. Try "orders-api timing out, Redis memory at 100%".
3. Save a failed fix and a working one, wait for processing, then rerun a similar alert.

The seeded incidents are synthetic sample data.
