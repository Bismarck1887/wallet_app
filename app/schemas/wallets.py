from enum import Enum
from uuid import UUID

from pydantic import BaseModel


class OperationType(str, Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"


class WalletOperation(BaseModel):
    operation_type: OperationType
    amount: int


class WalletBalanceResponse(BaseModel):
    wallet_uuid: UUID
    balance: int


class WalletOperationResponse(BaseModel):
    message: str