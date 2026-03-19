from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field


class OperationType(str, Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"


class WalletOperation(BaseModel):
    operation_type: OperationType
    amount: int = Field(..., gt=0)


class WalletOperationResponse(BaseModel):
    message: str


class WalletBalanceResponse(BaseModel):
    wallet_uuid: UUID
    balance: int