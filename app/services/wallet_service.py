from fastapi import HTTPException

wallets = {}


def process_wallet_operation(wallet_id: str, operation_type: str, amount: int):

    if wallet_id not in wallets:
        wallets[wallet_id]=0

    if operation_type == "DEPOSIT":
        wallets[wallet_id]+=amount

    elif operation_type =="WITHDRAW":
        if wallets[wallet_id]<amount:
            raise HTTPException(status_code=400, detail = "Недостаточно средств")
        wallets[wallet_id]-=amount
    

def get_wallet_balance(wallet_id:str):
    if wallet_id not in wallets:
        raise HTTPException(status_code=404, detail = "Такого кошелька ет в базе")
    return wallets[wallet_id]
