import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from orders import parse_items


def test_repeat_order_comes_from_geniffy_briefing():
    notes = 'Confirmed previous order. ORDER_JSON=' + json.dumps([
        {"name": "atta", "qty": 20, "unit": "kg"}
    ])
    result = parse_items("same as last week, plus 2 kg atta", notes)
    assert result == [{"name": "atta", "qty": 22.0, "unit": "kg"}]


def test_repeat_order_without_geniffy_memory_fails_closed():
    assert parse_items("same as last week, plus 2 kg atta", "") == []


def test_new_order_parses_catalogue_items():
    assert parse_items("2 kg atta and 1 kg rice", "") == [
        {"name": "atta", "qty": 2.0, "unit": "kg"},
        {"name": "rice", "qty": 1.0, "unit": "kg"},
    ]
