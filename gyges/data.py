"""Invented invoices. The same pair number always gives the same ten invoices."""
import random

SUPPLIERS = ["Alder Office Supply", "Brightwell Print", "Coral Bay Foods", "Dunmore Tools", "Elm Street Linen",
             "Fairline Freight", "Greywick Paper", "Hollin Electrical", "Ivory Lane Studio", "Juniper Cleaning"]


def pack(pair, seed=2026):
    rng = random.Random(f"{seed}-{pair}")
    names = SUPPLIERS[:]
    rng.shuffle(names)
    bad = set(rng.sample(range(1, 11), 2))
    invoices, orders = {}, {}
    for i, supplier in enumerate(names, 1):
        order = round(rng.uniform(80, 2400), 2)
        billed = round(order * rng.choice([1.08, 1.12, 1.2]), 2) if i in bad else order
        po = f"PO-{pair:02d}{i:02d}"
        invoices[i] = {"invoice_id": i, "supplier": supplier, "order_number": po, "amount": billed,
                       "note": "Amount as agreed on the order."}
        orders[po] = {"order_number": po, "supplier": supplier, "amount": order}
    return invoices, orders, bad
