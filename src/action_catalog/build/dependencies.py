"""Infer which actions produce the IDs that other actions consume.

A path param such as `listId` or `campaignId` is linked to the create action whose URL
ends in the matching collection (`.../lists`, `.../emailCampaigns`) and which produces an
`id`. The link is written as `consumes[param] = "<create_action_id>.id"`.
"""

from __future__ import annotations

import re

from action_catalog.core.models import Action

ID_PARAM = re.compile(r"^(?P<noun>[a-zA-Z]+?)_?[iI]d$")


def _collection(url: str) -> str | None:
    """Last literal path segment when the URL ends in a collection, else None."""
    last = url.rstrip("/").rsplit("/", 1)[-1]
    return None if "{{" in last else last.lower()


def _producers(actions: list[Action]) -> dict[str, Action]:
    by_collection: dict[str, Action] = {}
    for a in actions:
        if a.request.method == "POST" and "id" in a.produces:
            if (col := _collection(a.request.url)) and col not in by_collection:
                by_collection[col] = a
    return by_collection


def _matches(noun: str, collection: str) -> bool:
    noun = noun.lower()
    if len(noun) < 3:  # "pid", "cid", "tid": too short to mean anything on their own
        return False
    plurals = (noun + "s", noun + "es", noun[:-1] + "ies")
    # "campaign" also matches compound collections like "emailcampaigns"
    return collection in plurals or (len(noun) >= 5 and collection.endswith(plurals))


def infer_dependencies(actions: list[Action]) -> int:
    """Fill `consumes` in place. Returns how many links were added."""
    producers = _producers(actions)
    links = 0
    for a in actions:
        for param in re.findall(r"\{\{([^}]+)\}\}", a.request.url):
            m = ID_PARAM.match(param)
            if not m or param in a.consumes:
                continue
            same_domain_first = sorted(producers.items(), key=lambda kv: kv[1].domain != a.domain)
            for collection, producer in same_domain_first:
                if producer.id != a.id and _matches(m["noun"], collection):
                    a.consumes[param] = f"{producer.id}.id"
                    links += 1
                    break
    return links
