from random import Random
from analyzing.client import RestClient
from json import dumps

class ClientSingleton:
    _instance = None

    def __new__(cls, login, password, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(ClientSingleton, cls).__new__(cls, *args, **kwargs)
            cls._instance.client = RestClient(login, password)
        return cls._instance

class DataForSeo:
    def __init__(self, login, password):
        self.rest_client = ClientSingleton(login, password)

    def make_request(self, url):
        post_data = dict()
        post_data[len(post_data)] = dict(
            language_code="en",
            location_code=2840,
            keyword=url,
            calculate_rectangles=False
        )
        # POST /v3/serp/errors
        # the full list of possible parameters is available in documentation
        response = self.rest_client.client.post("/v3/serp/google/organic/live/advanced", post_data)
        return response
    

import asyncio
import aiohttp
import time
 

REQUESTS_PER_MINUTE_LIMIT = 2000
TIME_INTERVAL = 60 / REQUESTS_PER_MINUTE_LIMIT  # Time interval between each request


async def fetch_data(session, login, password, url):
    post_data = dict()
    post_data[len(post_data)] = dict(
        language_code="en",
        location_code=2840,
        keyword=url,
        calculate_rectangles=False
    )
    
    auth = aiohttp.BasicAuth(login, password)
    async with session.post("https://api.dataforseo.com/v3/serp/google/organic/live/advanced", auth=auth, data=dumps(post_data)) as response:
        return await response.json()


async def make_requests(login, password, urls):
    respons = []
    async with aiohttp.ClientSession() as session:
        tasks = []
        start_time = time.time()

        for i, url in enumerate(urls):
            task = fetch_data(session, login, password, url)
            tasks.append(task)
 
            if not (i+1)%2000:

                # Waiting for all requests to complete
                resp = await asyncio.gather(*tasks)

                # Calculating time elapsed
                elapsed_time = time.time() - start_time

                # If time taken is less than 60 seconds, sleep for the remaining time
                if elapsed_time < 60:
                    await asyncio.sleep(60 - elapsed_time)
                start_time = time.time()
                tasks = []
                respons.extend(resp)

        if tasks:
            # Waiting for all requests to complete
            resp = await asyncio.gather(*tasks)
            respons.extend(resp)
    return respons

if __name__ == '__main__':
    dataforseo = DataForSeo('alekcey.tkachov@gmail.com', 'bec3dd817235f3e7')
    res = asyncio.run(make_requests)
    print(res)

