import asyncio
from uuid import uuid4

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest.mark.asyncio
async def test_deposit_wallet(async_client):
    wallet_id = uuid4()

    response = await async_client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": 1000},
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Кошелек пополнен"}


@pytest.mark.asyncio
async def test_get_wallet_balance(async_client):
    wallet_id = uuid4()

    await async_client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": 1000},
    )

    response = await async_client.get(f"/api/v1/wallets/{wallet_id}")

    assert response.status_code == 200
    assert response.json()["wallet_uuid"] == str(wallet_id)
    assert response.json()["balance"] == 1000


@pytest.mark.asyncio
async def test_withdraw_wallet(async_client):
    wallet_id = uuid4()

    await async_client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": 1000},
    )

    response = await async_client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "WITHDRAW", "amount": 300},
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Средства списаны"}

    balance_response = await async_client.get(f"/api/v1/wallets/{wallet_id}")
    assert balance_response.status_code == 200
    assert balance_response.json()["balance"] == 700


@pytest.mark.asyncio
async def test_withdraw_insufficient_funds(async_client):
    wallet_id = uuid4()

    await async_client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": 100},
    )

    response = await async_client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "WITHDRAW", "amount": 200},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Insufficient funds"}


@pytest.mark.asyncio
async def test_get_nonexistent_wallet(async_client):
    wallet_id = uuid4()

    response = await async_client.get(f"/api/v1/wallets/{wallet_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Wallet not found"}


@pytest.mark.asyncio
async def test_invalid_amount(async_client):
    wallet_id = uuid4()

    response = await async_client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": -100},
    )

    print("STATUS:", response.status_code)
    print("BODY:", response.text)

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_concurrent_deposits():
    wallet_id = uuid4()

    async def make_deposit():
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.post(
                f"/api/v1/wallets/{wallet_id}/operation",
                json={"operation_type": "DEPOSIT", "amount": 100},
            )

    responses = await asyncio.gather(*[make_deposit() for _ in range(10)])

    for response in responses:
        assert response.status_code == 200

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        balance_response = await client.get(f"/api/v1/wallets/{wallet_id}")

    assert balance_response.status_code == 200
    assert balance_response.json()["balance"] == 1000


@pytest.mark.asyncio
async def test_concurrent_withdrawals(async_client):
    wallet_id = uuid4()

    await async_client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": 1000},
    )

    async def make_withdraw():
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.post(
                f"/api/v1/wallets/{wallet_id}/operation",
                json={"operation_type": "WITHDRAW", "amount": 300},
            )

    responses = await asyncio.gather(*[make_withdraw() for _ in range(5)])

    success_count = sum(1 for response in responses if response.status_code == 200)
    fail_count = sum(1 for response in responses if response.status_code == 400)

    assert success_count == 3
    assert fail_count == 2

    balance_response = await async_client.get(f"/api/v1/wallets/{wallet_id}")
    assert balance_response.status_code == 200
    assert balance_response.json()["balance"] == 100