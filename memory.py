
"""Geniffy-backed customer memory. Exact balances remain in SQLite."""
import hashlib
import logging
import re

from geniffy import Geniffy

log = logging.getLogger("khata.memory")
client = Geniffy()


def _space_id(shop: str, customer: str) -> str:
    raw = f"{shop.strip().lower()}::{customer.strip().lower()}"
    slug = re.sub(r"[^a-z0-9]+", "_", raw).strip("_")[:48] or "customer"
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:10]
    return f"khata_{slug}_{digest}"


def space_for(shop: str, customer: str):
    return client.space(_space_id(shop, customer))


def recall(shop: str, customer: str, cue: str) -> str:
    """Retrieve matching Geniffy memories as searchable text for order parsing."""
    try:
        results = space_for(shop, customer).search(cue, limit=20)
        return "\n".join(item.text for item in results if getattr(item, "text", None))
    except Exception as e:
        log.exception(
            "Geniffy recall failed (request id: %s)",
            getattr(e, "request_id", "?")
        )
        return ""


def remember(shop: str, customer: str, text: str):
    """Save user-provided facts and confirmed transaction outcomes."""
    try:
        space = space_for(shop, customer)
        source = space.memories.add(
            messages=[{"role": "user", "content": text}]
        )

        if source is not None and getattr(source, "id", None):
            space.sources.wait(source.id)

        return source
    except Exception as e:
        log.exception(
            "Geniffy save/wait failed (request id: %s)",
            getattr(e, "request_id", "?")
        )
        return None


def correct(shop: str, customer: str, memory_id: str, text: str):
    return space_for(shop, customer).memories.correct(memory_id, text)


def what_i_remember(shop: str, customer: str):
    """Retrieve saved customer history using Geniffy search."""
    try:
        space = space_for(shop, customer)

        results = space.search(
            "customer orders products quantities order dates "
            "order totals payments received ledger dues preferences",
            limit=20
        )

        if not results:
            return "No saved memories found for this customer yet."

        return "\n".join(
            f"• {item.text}" for item in results
        )

    except Exception as e:
        log.exception(
            "Geniffy customer search failed (request id: %s)",
            getattr(e, "request_id", "?")
        )
        return "Customer memory is temporarily unavailable. Please try again."


def forget(shop: str, customer: str) -> None:
    client.forget_space(_space_id(shop, customer))
