import argparse
import asyncio
from collections import Counter
from time import perf_counter

import httpx

from experiments.async_app import app

SCENARIOS = ('sync', 'async', 'blocking', 'threadpool')


async def run_scenario(
    client: httpx.AsyncClient,
    scenario: str,
    request_count: int,
    timeout: float,
) -> dict:
    started = perf_counter()

    async def request():
        return await asyncio.wait_for(
            client.get(f'/{scenario}'),
            timeout=timeout,
        )

    responses = await asyncio.gather(
        *(request() for _ in range(request_count)),
        return_exceptions=True,
    )
    elapsed = perf_counter() - started
    statuses = Counter(
        response.status_code
        for response in responses
        if isinstance(response, httpx.Response)
    )
    errors = Counter(
        f'{type(response).__name__}: {response}'
        for response in responses
        if isinstance(response, Exception)
    )

    return {
        'scenario': scenario,
        'requests': request_count,
        'elapsed_seconds': round(elapsed, 3),
        'successful_responses': statuses.get(200, 0),
        'status_codes': dict(statuses),
        'errors': dict(errors),
    }


async def main(request_count: int, timeout: float) -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url='http://experiment',
        timeout=timeout,
    ) as client:
        for scenario in SCENARIOS:
            result = await run_scenario(
                client,
                scenario,
                request_count,
                timeout,
            )
            print(result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Compara quatro formas de lidar com uma espera de 1s.'
    )
    parser.add_argument('--requests', type=int, default=200)
    parser.add_argument('--timeout', type=float, default=300)
    args = parser.parse_args()
    asyncio.run(main(args.requests, args.timeout))
