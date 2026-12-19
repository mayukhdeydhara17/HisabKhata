"""Exact money lives here (SQLite). Geniffy holds the soft memory."""
import json, sqlite3, datetime as dt

db = sqlite3.connect("khata.db", check_same_thread=False)
db.row_factory = sqlite3.Row
db.executescript("""
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, customer TEXT, items TEXT, total REAL,
  placed TEXT, deliver_on TEXT, delivered INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, customer TEXT, amount REAL, paid TEXT);
CREATE TABLE IF NOT EXISTS promises(id INTEGER PRIMARY KEY, customer TEXT, kind TEXT, due_on TEXT, note TEXT, done INTEGER DEFAULT 0);
""")
today = lambda: dt.date.today().isoformat()


def add_order(c, items, total, deliver_on=None):
    db.execute("INSERT INTO orders(customer,items,total,placed,deliver_on) VALUES(?,?,?,?,?)",
               (c, json.dumps(items), total, today(), deliver_on or today())); db.commit()


def last_order(c):
    r = db.execute("SELECT items FROM orders WHERE customer=? ORDER BY id DESC LIMIT 1", (c,)).fetchone()
    return json.loads(r["items"]) if r else []


def add_payment(c, amount):
    db.execute("INSERT INTO payments(customer,amount,paid) VALUES(?,?,?)", (c, amount, today())); db.commit()


def add_promise(c, kind, due_on, note):
    db.execute("INSERT INTO promises(customer,kind,due_on,note) VALUES(?,?,?,?)", (c, kind, due_on, note)); db.commit()


def dues(c):
    o = db.execute("SELECT COALESCE(SUM(total),0) s FROM orders WHERE customer=?", (c,)).fetchone()["s"]
    p = db.execute("SELECT COALESCE(SUM(amount),0) s FROM payments WHERE customer=?", (c,)).fetchone()["s"]
    return o - p


def daily():
    d = today()
    deliveries = [dict(r) for r in db.execute(
        "SELECT customer,items,deliver_on FROM orders WHERE delivered=0 AND deliver_on<=?", (d,))]
    custs = [r["customer"] for r in db.execute("SELECT DISTINCT customer FROM orders")]
    collect = [{"customer": c, "due": dues(c)} for c in custs if dues(c) > 0]
    promised = [dict(r) for r in db.execute("SELECT * FROM promises WHERE done=0 AND due_on<=?", (d,))]
    return {"date": d, "deliveries": deliveries, "collect": collect, "promises_due": promised}
