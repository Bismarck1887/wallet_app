from fastapi import FastAPI
from app.routers.wallet_routs import router as wallet_router

app = FastAPI(title="Wallet API")

app.include_router(wallet_router)


@app.get("/")
def root():
    return {"message": "Wallet API is running"}