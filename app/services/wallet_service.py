from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.wallet_repository import WalletRepository
from app.schemas.wallets import OperationType


class WalletService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = WalletRepository(session)

    async def process_operation(
        self,
        wallet_uuid: UUID,
        operation_type: OperationType,
        amount: int,
    ) -> str:
        async with self.session.begin():
            await self.repository.ensure_wallet_exists(wallet_uuid)
            wallet = await self.repository.get_wallet_for_update(wallet_uuid)

            if wallet is None:
                raise HTTPException(status_code=404, detail="Wallet not found")

            if operation_type == OperationType.DEPOSIT:
                wallet.balance += amount
                return "Кошелек пополнен"

            if operation_type == OperationType.WITHDRAW:
                if wallet.balance < amount:
                    raise HTTPException(status_code=400, detail="Insufficient funds")

                wallet.balance -= amount
                return "Средства списаны"

        raise HTTPException(status_code=400, detail="Invalid operation")

    async def get_balance(self, wallet_uuid: UUID) -> int:
        wallet = await self.repository.get_wallet(wallet_uuid)

        if wallet is None:
            raise HTTPException(status_code=404, detail="Wallet not found")

        return wallet.balance