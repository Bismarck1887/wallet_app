from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import uvicorn

from uuid import UUID
from enum import Enum

app = FastAPI()

wallets = {}


class OperationType(str, Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"


class WalletOperation(BaseModel):
    operation_type: OperationType
    amount: int = Field(...,gt=0)


@app.post("/api/v1/wallets/{wallet_uuid}/operation")
def wallet_operation(wallet_uuid: UUID, operation: WalletOperation):
    wallet_id = str(wallet_uuid)

    if wallet_id not in wallets:
        wallets[wallet_id]=0

    if operation.operation_type == OperationType.DEPOSIT:
        wallets[wallet_id]+=operation.amount

    elif operation.operation_type ==OperationType.WITHDRAW:
        if wallets[wallet_id]<operation.amount:
            raise HTTPException(status_code=400, detail = "Недостаточно средств")
        wallets[wallet_id]-=operation.amount
    return("Баланс кошелька пополнен")

@app.get("/api/v1/wallets/{wallet_uuid}")
def get_wallet_balance(wallet_uuid:UUID):
    wallet_id = str(wallet_uuid)
    if wallet_id not in wallets:
        raise HTTPException(status_code=404, detail = "Такого кошелька ет в базе")
    return{
        "ID кошелька": wallet_id,
        "Баланс": wallets[wallet_id]
         
    }


if __name__ == "__main__":
    uvicorn.run("main:app",reload = True)


