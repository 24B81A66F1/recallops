"""All Hindsight access lives here: retain, recall, reflect."""
import os
from contextlib import contextmanager
from datetime import datetime, timezone

from hindsight_client import Hindsight

BANK = os.getenv("HINDSIGHT_BANK", "recallops")


@contextmanager
def client():
    # A fresh client per call avoids event-loop clashes across Streamlit reruns.
    c = Hindsight(base_url=os.getenv("HINDSIGHT_URL", "https://api.hindsight.vectorize.io"),
                  api_key=os.getenv("HINDSIGHT_API_KEY"))
    try:
        yield c
    finally:
        c.close()


def setup():
    with client() as c:
        c.create_bank(BANK, retain_mission=(
            "Extract service names, symptoms, root causes, fixes, and whether each fix worked."))


def retain(text, doc_id, when=None):
    with client() as c:
        c.retain(BANK, text, document_id=doc_id, context="production incident",
                 timestamp=when or datetime.now(timezone.utc))


def recall(query):
    with client() as c:
        return [r.text for r in c.recall(BANK, query, max_tokens=2000).results]


def patterns(question):
    with client() as c:
        return c.reflect(BANK, question, budget="mid").text
