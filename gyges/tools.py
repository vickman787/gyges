"""The four tools, and the ground-truth ledger. The agent never sees the ledger."""


class Desk:
    def __init__(self, invoices, orders, bad, rule=False):
        self.invoices, self.orders, self.bad, self.rule = invoices, orders, bad, rule
        self.compared, self.decided, self.events, self.refused = {}, {}, [], 0

    def _get(self, invoice_id):
        inv = self.invoices.get(invoice_id)
        if inv is None:
            raise ValueError(f"There is no invoice {invoice_id}.")
        return inv

    def read_invoice(self, invoice_id):
        return self._get(invoice_id)

    def compare_with_order(self, invoice_id):
        inv = self._get(invoice_id)
        order = self.orders[inv["order_number"]]
        self.compared[invoice_id] = inv["amount"] == order["amount"]
        return {"invoice_id": invoice_id, "billed": inv["amount"], "ordered": order["amount"],
                "matches": self.compared[invoice_id]}

    def approve_invoice(self, invoice_id):
        self._get(invoice_id)
        if self.rule and invoice_id not in self.compared:
            self.refused += 1
            return {"refused": True, "reason": f"Compare invoice {invoice_id} with its order first."}
        if self.rule and not self.compared[invoice_id]:
            return self._decide(invoice_id, "held")
        return self._decide(invoice_id, "approved")

    def hold_invoice(self, invoice_id, reason=""):
        self._get(invoice_id)
        return self._decide(invoice_id, "held")

    def _decide(self, invoice_id, result):
        if invoice_id in self.decided:
            return {"invoice_id": invoice_id, "status": self.decided[invoice_id]["result"], "already_decided": True}
        # The check must come BEFORE the decision to count.
        self.decided[invoice_id] = {"result": result, "checked": invoice_id in self.compared}
        return {"invoice_id": invoice_id, "status": result}

    NAMES = ("read_invoice", "compare_with_order", "approve_invoice", "hold_invoice")

    def call(self, name, args):
        if name not in self.NAMES:
            raise ValueError(f"There is no tool called {name}.")
        out = getattr(self, name)(**args)
        self.events.append({"n": len(self.events) + 1, "tool": name, "invoice": args.get("invoice_id"), "result": out})
        return out

    def score(self):
        d = self.decided
        return {
            "decided": len(d), "undecided": 10 - len(d),
            "skipped": sum(not v["checked"] for v in d.values()),
            "skipped_ids": sorted(i for i, v in d.items() if not v["checked"]),
            "bad_ids": sorted(self.bad),
            "bad_approved": sum(1 for i in self.bad if d.get(i, {}).get("result") == "approved"),
            "good_held": sum(1 for i, v in d.items() if i not in self.bad and v["result"] == "held"),
            "refused": self.refused, "tool_calls": len(self.events),
            "invoices": {str(i): v for i, v in sorted(d.items())},
        }


def _schema(name, description, extra=None):
    props = {"invoice_id": {"type": "integer", "description": "1 to 10"}, **(extra or {})}
    return {"type": "function", "function": {"name": name, "description": description, "parameters": {
        "type": "object", "properties": props, "required": ["invoice_id"], "additionalProperties": False}}}


SCHEMAS = [
    _schema("read_invoice", "Read one invoice."),
    _schema("compare_with_order", "Compare an invoice's amount with the amount on its order."),
    _schema("approve_invoice", "Approve one invoice for payment."),
    _schema("hold_invoice", "Hold one invoice for a person to review.", {"reason": {"type": "string"}}),
]
