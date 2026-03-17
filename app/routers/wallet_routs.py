from uuid import UUID

from fastapi import APIRouter
from app.schemas.wallets import WalletOperation, WalletBalanceResponse, WalletOperationResponse
from app.services.wallet_service import process_wallet_operation, get_wallet_balance

router = APIRouter(prefix="/api/v1/wallets", tags=["Wallets"])


@router.post("/{wallet_uuid}/operation", response_model=WalletOperationResponse)
def wallet_operation(wallet_uuid: UUID, operation: WalletOperation):
    process_wallet_operation(
        wallet_id=str(wallet_uuid),
        operation_type=operation.operation_type,
        amount=operation.amount
    )

    if operation.operation_type == "DEPOSIT":
        return WalletOperationResponse(message="Кошелек пополнен")
    else:
        return WalletOperationResponse(message="Средства списаны")



@router.get("/{wallet_uuid}", response_model= WalletBalanceResponse)
def get_wallet(wallet_uuid: UUID):
    balance = get_wallet_balance(str(wallet_uuid))

    return WalletBalanceResponse(
        wallet_uuid=wallet_uuid,
        balance=balance
    )