from random import Random
from analyzing.client import RestClient
import pandas as pd
from json import dumps
import os

class ClientSingleton:
    _instance = None

    def __new__(cls, login, password, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(ClientSingleton, cls).__new__(cls, *args, **kwargs)
            cls._instance.client = RestClient(login, password)
        return cls._instance

class DataForSeo:
    def __init__(self, first_layer_links, root_folder, cluster,seo_login, seo_pass, data_for_seo_type, **kwargs):
        self.root_folder = root_folder
        self.cluster = cluster
        self.seo_login = seo_login
        self.seo_pass = seo_pass
        self.domains = first_layer_links
        self.data_for_seo_type = data_for_seo_type
        self.fetched_df = pd.DataFrame()
    
    def fetch(self) -> pd.DataFrame: # type: ignore
        
        if isinstance(self.domains, list):
            list_urls = [i["URL"] for i in self.domains]
        else:
            list_urls = self.domains['Referring page URL'].to_list()
        
        responses = asyncio.run(make_requests(self.seo_login, self.seo_pass, list_urls, self.data_for_seo_type))
        rows = []
        for res in responses:
            url = res.get('tasks', [{}])[0].get('data', {}).get('keyword', '')
            result = res.get('tasks', [{}])[0].get('result', [{}])
            is_indexed = any(r.get('keyword') == url and r.get("items") is not None for r in result)

            row = {"Referring page URL": url.replace('site:', ""), "is_indexed":is_indexed}
            rows.append(row)
        self.fetched_df = pd.DataFrame(rows, columns=["Referring page URL", "is_indexed"])
        
        return self.fetched_df
    
    def make_analyzer(self, *args,  **kwargs):
        pass    

    def save_to_file(self, file_full_path = ""):
        if file_full_path:
            file_name = os.path.basename(file_full_path).split('.')[0]
            file_path = f'{self.root_folder}/{file_name}_indexed.xlsx'
            if os.path.exists(file_path):
                # If the file exists, append the data
                existing_df = pd.read_excel(file_path)  # Read the existing data
                new_df = pd.concat([existing_df, self.fetched_df], ignore_index=True)  # Append new data
                new_df.to_excel(file_path, index=False, engine='openpyxl')  # Save back to the file
            else:
                # If the file doesn't exist, create it and add the data
                os.makedirs(self.root_folder, exist_ok=True)
                self.fetched_df.to_excel(file_path, index=False, engine='openpyxl')
        # self.fetched_df.to_excel(f'{self.root_folder}/indexed.xlsx', index=False)


import asyncio
import aiohttp
import time
 

REQUESTS_PER_MINUTE_LIMIT = 2000
TIME_INTERVAL = 60 / REQUESTS_PER_MINUTE_LIMIT  # Time interval between each request


async def fetch_data(session, login, password, url):
    post_data_list = []
    post_data = dict(
        language_code="en",
        location_code=2840,
        keyword=f"site:{url}",
        device="desktop",
        depth=100,
        os="windows"
    )
    post_data_list.append(post_data)
    
    auth = aiohttp.BasicAuth(login, password)
    try:
        url = "https://api.dataforseo.com/v3/serp/google/organic/live/advanced"
        async with session.post(url, auth=auth, data=dumps(post_data_list)) as response:
            return await response.json()
    except Exception as ex:
        print(str(ex))
        return {}
    
async def fetch_data_normal_priority(session, login, password, url):
    post_data_list = []
    post_data = dict(
        language_code="en",
        location_code=2840,
        keyword=f"site:{url}",
        device="desktop",
        depth=100,
        os="windows"
    )
    post_data_list.append(post_data)
    
    auth = aiohttp.BasicAuth(login, password)
    try:
        url = "https://api.dataforseo.com/v3/serp/google/organic/task_post"
        async with session.post(url, auth=auth, data=dumps(post_data_list)) as response:
            res_json = await response.json()
        
        resp_id = ''

        resp_tasks = res_json.get('tasks', [])
        if resp_tasks:
            for resp_task in resp_tasks:
                id = resp_task.get('id', None)
                if id:
                    resp_id = id
                    break
        url = f"https://api.dataforseo.com/v3/serp/google/organic/task_get/regular/{resp_id}"
        while True:
            async with session.get(url, auth=auth) as response:
                res_json = await response.json()
                if res_json['tasks'][0]['status_code'] == 20000 or res_json['tasks'][0]['result']:
                    return res_json
                await asyncio.sleep(10)
    except Exception as ex:
        print(str(ex))
        return {}
    
async def make_requests(login, password, urls, data_for_seo_type):
    respons = []
    async with aiohttp.ClientSession() as session:
        tasks = []
        start_time = time.time()

        for i, url in enumerate(urls):
            if data_for_seo_type == "Live":
                fetch_method = fetch_data
            elif data_for_seo_type == "Regular":
                fetch_method = fetch_data_normal_priority
            # task = fetch_data(session, login, password, url)
            task = fetch_method(session, login, password, url)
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

# if __name__ == '__main__':
#     dataforseo = DataForSeo('alekcey.tkachov@gmail.com', 'bec3dd817235f3e7')
#     res = asyncio.run(make_requests)
#     print(res)

