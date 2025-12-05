import asyncio
import uuid
import aiohttp

async def main():
    async def transfer(from_account, to_account, amount, request_id = None):
        if request_id is None:
            request_id = str(uuid.uuid4())
        async with aiohttp.ClientSession() as session:
            async with session.post(
                    'http://localhost:8000/api/transfer', 
                    json={'from': from_account, 'to': to_account, 'amount': amount, 'request_id': request_id}
                ) as response:
                result = await response.json()
                print(result)
    
    async with aiohttp.ClientSession() as session:
        async with session.post('http://localhost:8000/api/wallets/', json={'account': 'account 1', 'balance': 55}) as response:
            acc1 = await response.json()
            print(acc1)
        async with session.post('http://localhost:8000/api/wallets/', json={'account': 'account 2', 'balance': 0}) as response:
            acc2 = await response.json()
            print(acc2)
    
    await asyncio.gather(
        transfer(acc1['account'], acc2['account'], 10),
        transfer(acc1['account'], acc2['account'], 10),
        transfer(acc1['account'], acc2['account'], 10),
        transfer(acc1['account'], acc2['account'], 10),
        transfer(acc1['account'], acc2['account'], 10),
        transfer(acc1['account'], acc2['account'], 10),
        transfer(acc1['account'], acc2['account'], 10),
        transfer(acc1['account'], acc2['account'], 10),
        transfer(acc1['account'], acc2['account'], 10),
        transfer(acc1['account'], acc2['account'], 10),
    )
    async with aiohttp.ClientSession() as session:
        async with session.get('http://localhost:8000/api/wallets/') as response:
            res = await response.json()
            print(res)
    
    request_id = str(uuid.uuid4())
    await asyncio.gather(
        transfer(acc2['account'], acc1['account'], 10, request_id),
        transfer(acc2['account'], acc1['account'], 10, request_id),
        transfer(acc2['account'], acc1['account'], 10, request_id),
        transfer(acc2['account'], acc1['account'], 10, request_id),
        transfer(acc2['account'], acc1['account'], 10, request_id),
        transfer(acc2['account'], acc1['account'], 10, request_id),
        transfer(acc2['account'], acc1['account'], 10, request_id),
        transfer(acc2['account'], acc1['account'], 10, request_id),
        transfer(acc2['account'], acc1['account'], 10, request_id),
        transfer(acc2['account'], acc1['account'], 10, request_id),
    )
    async with aiohttp.ClientSession() as session:
        async with session.get('http://localhost:8000/api/wallets/') as response:
            res = await response.json()
            print(res)
        async with session.delete(f'http://localhost:8000/api/wallets/{acc1["id"]}/'):
            pass
        async with session.delete(f'http://localhost:8000/api/wallets/{acc2["id"]}/'):
            pass

asyncio.run(main())