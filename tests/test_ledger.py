import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import ledger


def test_half_payment_leaves_due():
    customer = "t_demo_ledger_test"
    for table in ("orders", "payments", "promises"):
        ledger.db.execute(f"DELETE FROM {table} WHERE customer=?", (customer,))
    ledger.db.commit()
    ledger.add_order(customer, [{"name": "atta", "qty": 20, "unit": "kg"}], 900)
    ledger.add_payment(customer, 450)
    assert ledger.dues(customer) == 450
    for table in ("orders", "payments", "promises"):
        ledger.db.execute(f"DELETE FROM {table} WHERE customer=?", (customer,))
    ledger.db.commit()
