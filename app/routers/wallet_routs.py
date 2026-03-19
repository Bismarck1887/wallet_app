from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.schemas.wallets import (
    WalletOperation,
    WalletOperationResponse,
    WalletBalanceResponse,
)
from app.services.wallet_service import WalletService

router = APIRouter(prefix="/api/v1/wallets", tags=["Wallets"])


@router.post("/{wallet_uuid}/operation", response_model=WalletOperationResponse)
async def wallet_operation(
    wallet_uuid: UUID,
    operation: WalletOperation,
    db: AsyncSession = Depends(get_db),
):
    service = WalletService(db)

    message = await service.process_operation(
        wallet_uuid=wallet_uuid,
        operation_type=operation.operation_type,
        amount=operation.amount,
    )

    return WalletOperationResponse(message=message)


@router.get("/{wallet_uuid}", response_model=WalletBalanceResponse)
async def get_wallet_balance(
    wallet_uuid: UUID,
    db: AsyncSession = Depends(get_db),
):
    service = WalletService(db)
    balance = await service.get_balance(wallet_uuid)

    return WalletBalanceResponse(
        wallet_uuid=wallet_uuid,
        balance=balance,
    )