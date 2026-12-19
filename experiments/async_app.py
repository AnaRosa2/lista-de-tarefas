import asyncio
import time

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool

app = FastAPI(title='Experimento de concorrencia assincrona')


@app.get('/sync')
def endpoint_sync():
    time.sleep(1)
    return {'scenario': 'sync'}


@app.get('/async')
async def endpoint_async():
    await asyncio.sleep(1)
    return {'scenario': 'async'}


@app.get('/blocking')
async def endpoint_blocking():
    time.sleep(1)
    return {'scenario': 'blocking'}


@app.get('/threadpool')
async def endpoint_threadpool():
    await run_in_threadpool(time.sleep, 1)
    return {'scenario': 'threadpool'}
