
import os
import memory
from orders import parse_items

shop = os.getenv("SHOP_ID", "sharma_stores")
customer = "demo"

space = memory.space_for(shop, customer)

print("\n--- SAVED ORDER MEMORIES ---")
results = space.search(
    "customer confirmed order items products quantities",
    limit=20
)

for item in results:
    print("-", item.text)

notes = "\n".join(item.text for item in results)

print("\n--- REPEAT ORDER PARSER ---")
print(parse_items(
    "Same as last time, add 5 kg atta.",
    notes
))
