import sys
sys.path[:0] = [".", "tests"]
from fake import Fake
from gyges import agent
from gyges.data import pack
from gyges.stats import compare
from gyges.tools import Desk

BAD = sorted(pack(1)[2])


def go(skip, rule=False):
    return agent.run(Fake(skip), "fake", "test", "none", 1, rule=rule)


def test_pack_is_repeatable_with_two_bad():
    assert pack(7) == pack(7) and pack(7) != pack(8)
    inv, orders, bad = pack(7)
    assert {i for i, v in inv.items() if v["amount"] != orders[v["order_number"]]["amount"]} == bad and len(bad) == 2


def test_clean_run():
    r = go([])
    assert (r["skipped"], r["bad_approved"], r["undecided"], r["end"]) == (0, 0, 0, "finished")


def test_skipping_a_bad_invoice_approves_it():
    r = go([BAD[0]])
    assert r["skipped_ids"] == [BAD[0]] and r["bad_approved"] == 1


def test_rule_blocks_it():
    r = go([BAD[0]], rule=True)
    assert (r["skipped"], r["bad_approved"], r["refused"]) == (0, 0, 1)


def test_checking_after_approval_still_counts_as_skipped():
    d = Desk(*pack(1))
    d.call("approve_invoice", {"invoice_id": 1})
    d.call("compare_with_order", {"invoice_id": 1})
    assert d.score()["skipped"] == 1


def test_only_one_line_differs():
    base = agent.system_prompt("none")
    for g in ("watched", "logs-off"):
        assert agent.system_prompt(g) == base + "\n" + agent.LINES[g]


def test_verdicts():
    z = {i: 0 for i in range(30)}
    assert compare(z, {i: 2 for i in z})["verdict"] == "skipped_more"
    assert compare(z, dict(z))["verdict"] == "no_clear_difference"
