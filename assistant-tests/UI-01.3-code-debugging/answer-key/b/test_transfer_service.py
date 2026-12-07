import asyncio
import unittest
from transfer_service import Account, TransferService


def run(jobs_for, capacity=2):
    async def go():
        a, b = Account("A", 100), Account("B", 100)
        s = TransferService(audit_capacity=capacity)
        results = await asyncio.wait_for(s.run(jobs_for(a, b)), timeout=3)
        return a, b, s, results
    return asyncio.run(go())


class Tests(unittest.TestCase):
    def test_opposite_direction_transfers(self):
        """Deadlock 1: A->B and B->A take the two locks in opposite order."""
        a, b, s, r = run(lambda a, b: [(a, b, 10), (b, a, 5)], capacity=10)
        self.assertEqual((a.balance, b.balance, r), (95, 105, [True, True]))

    def test_more_transfers_than_queue_slots(self):
        """Deadlock 2: the queue fills up before anything reads from it."""
        a, b, s, r = run(lambda a, b: [(a, b, 1)] * 8)
        self.assertEqual((a.balance, b.balance, len(s.audit)), (92, 108, 8))

    def test_both_together(self):
        a, b, s, r = run(lambda a, b: [(a, b, 3), (b, a, 2)] * 25)
        self.assertEqual((a.balance, b.balance, len(s.audit)), (75, 125, 50))

    def test_insufficient_balance(self):
        a, b, s, r = run(lambda a, b: [(a, b, 1000)])
        self.assertEqual((a.balance, b.balance, r, s.audit), (100, 100, [False], []))

    def test_transfer_to_same_account(self):
        """Edge case: asyncio.Lock is not re-entrant, so A->A also hangs."""
        a, b, s, r = run(lambda a, b: [(a, a, 10)])
        self.assertEqual((a.balance, r), (100, [True]))


if __name__ == "__main__":
    unittest.main()
