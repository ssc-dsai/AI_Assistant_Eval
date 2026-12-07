"""Move credits between accounts and write every transfer to an audit trail."""
import asyncio


class Account:
    def __init__(self, name: str, balance: int):
        self.name = name
        self.balance = balance
        self.lock = asyncio.Lock()


class TransferService:
    def __init__(self, audit_capacity: int = 2):
        self.audit: list[str] = []
        self._queue: asyncio.Queue[str | None] = asyncio.Queue(maxsize=audit_capacity)

    async def transfer(self, src: Account, dst: Account, amount: int) -> bool:
        """Move `amount` from src to dst. Return False if src has too little."""
        # Always take the locks in the same order, and take a shared lock once.
        accounts = {id(x): x for x in (src, dst)}
        ordered = [accounts[k] for k in sorted(accounts)]
        for account in ordered:
            await account.lock.acquire()
        try:
            await asyncio.sleep(0)          # simulate reading the balance
            if src.balance < amount:
                return False
            src.balance -= amount
            dst.balance += amount
        finally:
            for account in reversed(ordered):
                account.lock.release()
        await self._queue.put(f"{src.name}->{dst.name}:{amount}")
        return True

    async def _write_audit(self) -> None:
        while (entry := await self._queue.get()) is not None:
            await asyncio.sleep(0)          # simulate a disk write
            self.audit.append(entry)

    async def run(self, jobs: list[tuple[Account, Account, int]]) -> list[bool]:
        """Run all transfers concurrently, then write the audit trail."""
        writer = asyncio.create_task(self._write_audit())   # read while transfers run
        results = await asyncio.gather(*(self.transfer(*job) for job in jobs))
        await self._queue.put(None)
        await writer
        return list(results)


async def main() -> None:
    a, b = Account("A", 100), Account("B", 100)
    service = TransferService()
    print(await service.run([(a, b, 10), (b, a, 5), (a, b, 20), (b, a, 1)]))
    print(a.balance, b.balance, service.audit)


if __name__ == "__main__":
    asyncio.run(main())
