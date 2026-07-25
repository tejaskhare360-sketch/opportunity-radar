"""
Thin wrapper around Storage that answers one question for a whole batch:
"which of these opportunities have I never seen before?"
Kept separate from Storage so the "what counts as new" policy can evolve
(e.g. fuzzy title matching later) without touching the DB layer.
"""
from typing import List
from core.models import Opportunity
from core.storage import Storage


def filter_new(opportunities: List[Opportunity], storage: Storage) -> List[Opportunity]:
    new_ones = []
    seen_keys_this_batch = set()

    for o in opportunities:
        if o.dedup_key in seen_keys_this_batch:
            continue  # duplicate within this same batch, not just vs. history
        if storage.is_new(o):
            storage.save(o)
            new_ones.append(o)
        seen_keys_this_batch.add(o.dedup_key)

    return new_ones
