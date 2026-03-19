from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.wallet import Wallet


class WalletRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_wallet(self, wallet_uuid: UUID) -> Wallet | None:
        result = await self.session.execute(
            select(Wallet).where(Wallet.uuid == wallet_uuid)
        )
        return result.scalar_one_or_none()

    async def get_wallet_for_update(self, wallet_uuid: UUID) -> Wallet | None:
        result = await self.session.execute(
            select(Wallet)
            .where(Wallet.uuid == wallet_uuid)
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def ensure_wallet_exists(self, wallet_uuid: UUID) -> None:
        stmt = insert(Wallet).values(uuid=wallet_uuid, balance=0)
        stmt = stmt.on_conflict_do_nothing(index_elements=[Wallet.uuid])
        await self.session.execute(stmt)