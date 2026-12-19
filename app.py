import json
import logging
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
load_dotenv()  # load local .env before the Geniffy client is initialized

import ledger
import memory
from orders import PRICES, parse_items

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("khata")

SHOP = os.environ.get("SHOP_ID", "sharma_stores")
app = FastAPI(title="হিসাবখাতা (HisabKhata)", description="Memory-first order and credit tracker for neighbourhood shops")


class Msg(BaseModel):
    customer: str = Field(min_length=1, max_length=80)
    message: str = Field(min_length=1, max_length=1000)
    paid_amount: float = Field(default=0, ge=0)
    expected_items: list[dict] | None = None


class Pay(BaseModel):
    customer: str = Field(min_length=1, max_length=80)
    amount: float = Field(gt=0)
    promise_due_on: str | None = None



def _resolve_order(customer: str, message: str):
    cue = message + "\\nRetrieve the last confirmed order with exact item names and quantities. Return its ORDER_JSON record."
    notes = memory.recall(SHOP, customer, cue)
    return notes, parse_items(message, notes)


def _order_total(items):
    return round(sum(PRICES[i["name"]] * i["qty"] for i in items), 2)


def _same_items(left, right):
    def normal(items):
        return sorted((str(i.get("name", "")).lower(), round(float(i.get("qty", 0)), 4),
                       str(i.get("unit", "kg")).lower()) for i in (items or []))
    return normal(left) == normal(right)


@app.post("/preview-order")
def preview_order(m: Msg):
    customer = m.customer.strip()
    if not customer:
        raise HTTPException(422, "ক্রেতার নাম লিখুন")
    notes, items = _resolve_order(customer, m.message)
    if not items:
        return {"items": [], "total": 0, "previous_due": ledger.dues(customer),
                "memory_used": bool(notes),
                "message": "অর্ডার তৈরি করা যায়নি। আগের মতো অর্ডারের জন্য আগে এই ক্রেতার একটি নিশ্চিত অর্ডার সেভ করুন।"}
    total = _order_total(items)
    if m.paid_amount > total:
        raise HTTPException(422, "জমা টাকা অর্ডারের মোটের বেশি হতে পারে না")
    return {"items": items, "total": total, "paid": m.paid_amount,
            "previous_due": ledger.dues(customer), "memory_used": bool(notes),
            "message": "এটা শুধু প্রিভিউ। এখনও কিছুই সেভ হয়নি।"}


@app.post("/order")
def order(m: Msg):
    customer = m.customer.strip()
    if not customer:
        raise HTTPException(422, "ক্রেতার নাম লিখুন")
    notes, items = _resolve_order(customer, m.message)
    if not items:
        return {"items": [], "total": 0, "previous_due": ledger.dues(customer),
                "due_now": ledger.dues(customer), "memory_used": bool(notes),
                "message": "কোনো অর্ডার তৈরি হয়নি। আগের মতো অর্ডারের জন্য আগে এই ক্রেতার একটি নিশ্চিত অর্ডার সেভ করুন।"}
    if m.expected_items is not None and not _same_items(items, m.expected_items):
        raise HTTPException(409, "প্রিভিউয়ের পর অর্ডার বদলে গেছে। নিশ্চিত করার আগে আবার প্রিভিউ দেখুন।")
    total = _order_total(items)
    if m.paid_amount > total:
        raise HTTPException(422, "জমা টাকা অর্ডারের মোটের বেশি হতে পারে না")
    previous_due = ledger.dues(customer)
    ledger.add_order(customer, items, total)
    if m.paid_amount:
        ledger.add_payment(customer, m.paid_amount)
    due_now = ledger.dues(customer)
    saved_source = memory.remember(SHOP, customer,
        f"{ledger.today()}: confirmed order from customer message: {m.message!r}. "
        f"Order total Rs {total:.2f}. ORDER_JSON={json.dumps(items, separators=(',', ':'))}. "
        f"Payment received Rs {m.paid_amount:.2f}. Current ledger due Rs {due_now:.2f}.")
    return {"items": items, "total": total, "paid": m.paid_amount,
            "previous_due": previous_due, "due_now": due_now,
            "memory_used": bool(notes), "memory_saved": saved_source is not None,
            "flag": f"আগে থেকেই ₹{previous_due:.0f} বাকি ছিল" if previous_due > 0 else None}


@app.post("/payment")
def payment(p: Pay):
    customer = p.customer.strip()
    if not customer:
        raise HTTPException(422, "ক্রেতার নাম লিখুন")
    current_due = ledger.dues(customer)
    if p.amount > current_due:
        raise HTTPException(422, f"জমা টাকা বাকির (₹{current_due:.2f}) চেয়ে বেশি হতে পারে না")
    ledger.add_payment(customer, p.amount)
    if p.promise_due_on:
        ledger.add_promise(customer, "payment", p.promise_due_on, "promised balance")
    due_now = ledger.dues(customer)
    text = f"{ledger.today()}: confirmed payment received Rs {p.amount:.2f}. Current ledger due Rs {due_now:.2f}."
    if p.promise_due_on:
        text += f" Customer promised to pay remaining balance by {p.promise_due_on}."
    saved_source = memory.remember(SHOP, customer, text)
    return {"due_now": due_now, "memory_saved": saved_source is not None}


@app.get("/reminder/{customer}")
def reminder(customer: str):
    d = ledger.dues(customer)
    return {"draft": f"নমস্কার {customer}, একটু মনে করিয়ে দিচ্ছি: {SHOP}-এ আপনার ₹{d:.0f} বাকি আছে। সুবিধামতো মিটিয়ে দেবেন। ধন্যবাদ!"}


@app.get("/daily")
def daily():
    return ledger.daily()


@app.get("/remember/{customer}")
def remember_view(customer: str):
    try:
        return {"memory": str(memory.what_i_remember(SHOP, customer))}
    except Exception as e:
        log.exception("Geniffy context failed (request id: %s)", getattr(e, "request_id", "?"))
        raise HTTPException(503, "Geniffy মেমোরি এখন সাময়িকভাবে পাওয়া যাচ্ছে না")


@app.delete("/customer/{customer}")
def forget_me(customer: str):
    memory.forget(SHOP, customer)
    return {"forgotten": customer}


app.mount("/", StaticFiles(directory="static", html=True), name="static")
