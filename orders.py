import json
import re

PRICES = {"atta": 45, "rice": 60, "dal": 120, "sugar": 42, "oil": 150}


def order_from_memory(notes: str):
    """Read a previous order from Geniffy structured or extracted memory facts."""
    notes = notes or ""
    for line in reversed(notes.splitlines()):
        marker = "ORDER_JSON="
        if marker in line:
            try:
                value = json.loads(line.split(marker, 1)[1].strip())
                if isinstance(value, list) and all(
                    isinstance(i, dict) and i.get("name") in PRICES and
                    isinstance(i.get("qty"), (int, float)) and i["qty"] > 0
                    for i in value
                ):
                    return [dict(i) for i in value]
            except (ValueError, TypeError):
                pass

    found = {}
    patterns = [
        # Geniffy extracted fact: "A customer order for 10 kg rice was confirmed..."
        re.compile(r"\border for\s+(\d+(?:\.\d+)?)\s*(kg|kgs|l|litres?)?\s+([a-z]+)\b", re.I),
        # Geniffy extracted fact: "The customer ordered 10 kg rice..."
        re.compile(r"\bordered\s+(\d+(?:\.\d+)?)\s*(kg|kgs|l|litres?)?\s+([a-z]+)\b", re.I),
        re.compile(r"\b(?:order items are|items are|lists?)\s+([a-z]+)\s+with\s+(?:a\s+)?quantity\s+(?:of\s+)?(\d+(?:\.\d+)?)\s*(kg|kgs|l|litres?)?", re.I),
        re.compile(r"\b([a-z]+)\s+(?:was\s+)?ordered\s+(\d+(?:\.\d+)?)\s*(kg|kgs|l|litres?)?", re.I),
    ]
    for line in notes.splitlines():
        for pattern in patterns:
            match = pattern.search(line)
            if not match:
                continue
            first, second, third = match.groups()
            # The first two patterns capture quantity, unit, item; older patterns
            # capture item, quantity, unit.
            if first.replace(".", "", 1).isdigit():
                qty, unit, name = first, second, third
            else:
                name, qty, unit = first, second, third
            name = name.lower()
            if name in PRICES:
                found[name] = {"name": name, "qty": float(qty),
                               "unit": "l" if (unit or "").lower().startswith("l") else "kg"}
            break
    return list(found.values())


def parse_items(message: str, memory_notes: str):
    """Repeat orders are based on facts retrieved from Geniffy memory."""
    text = message.lower()
    repeat = bool(re.search(r"same as|like last|usual order|previous order|repeat", text))
    items = order_from_memory(memory_notes) if repeat else []
    if repeat and not items:
        return []
    for qty, unit, name in re.findall(r"(\d+(?:\.\d+)?)\s*(kg|kgs|l|litre|litres)?\s*([a-z]+)", text):
        if name not in PRICES:
            continue
        amount = float(qty)
        hit = next((i for i in items if i["name"] == name), None)
        if hit:
            hit["qty"] += amount
        else:
            items.append({"name": name, "qty": amount,
                          "unit": "l" if unit in ("l", "litre", "litres") else "kg"})
    return items
