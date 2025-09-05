import requests
from requests.cookies import RequestsCookieJar
import json
import pandas as pd



url = """https://app.ahrefs.com/v4/seBacklinksExport?input={"best_links_filter":"showAll","params":{"timeout":null,"shape":[{"f":["Direct",{"m":"None","f":["Backlink","source","link","id"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","url","URL"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","similarity hash"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","domain name","root domain hash"]}]},{"f":["Agg",["Count",{"m":"None","f":["Backlink","source","link","id"]}]]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","page","title"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","url","tkLinkContext input"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","page","languages"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","page","powered by"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","type"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","crawl","redirect code"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","first seen"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","lost deindexed","lost reason"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","deindexed","drop reason"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","crawl","HTTP code"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","discovered status"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","page","author"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","is dofollow"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","is nofollow"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","is UGC"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","is sponsored"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","is content"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","domain","DR"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","domain","search","traffic"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","domain","search","positions"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","domain name","is root"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","domain name","root name"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","search","traffic"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","search","positions"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","page","external links"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","links","ur"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","last visited"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","links","ref domains"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","page","links","linked domains"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","left snippet"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","anchor"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","right snippet"]}]},{"f":["Direct",{"m":"None","f":["Backlink","target","url","URL"]}]},{"f":["Direct",{"m":"None","f":["Backlink","target","url","tkLinkContext input"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","JS crawl"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","HTTP crawl"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","redirect chain","kind"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","redirect chain","URL"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","redirect chain","tkLinkContext_input"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","lost deindexed","broken redirect source"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","lost deindexed","broken redirect new target"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","lost deindexed","broken redirect reason"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","last seen"]}]},{"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","last discovered"]}]}],"drop_for_report__order_by":[["Desc",["Direct",{"m":"None","f":["Backlink","source","page","search","traffic"]}]],["Desc",["Direct",{"m":"None","f":["Backlink","source","page","links","ur"]}]]],"drop_for_report__offset":0,"drop_for_report__size":100,"filter":null},"se_params":{"multiTarget":["Single",{"protocol":"https","mode":"exact","target":"www.slotozilla.com/uk/free-slots"}],"protocol":"https","mode":"exact","target":"www.slotozilla.com/uk/free-slots","since":"2024-06-23","history_mode":"recent"},"aggregation":"1_per_domain"}
"""



with open('cookies.json') as f:
    data = json.load(f)
headers = {}
cookies = {}
for item in data:
    cookies[item['name']] = item['value']

jar = RequestsCookieJar()
for k, v in cookies.items():
    jar.set(k, v)

headers['Priority'] = "u=1, i"
headers["Referer"] = "https://app.ahrefs.com/v2-site-explorer/refdomains?anchorRules=&bestFilter=all&domainNameRules=&followType=all&highlightChanges=none&history=all&ipRules=&limit=50&mode=exact&offset=0&refPageAuthorRules=&refPageTitleRules=&refPageUrlRules=&sort=Dr&sortDirection=desc&surroundingRules=&target=grandcasino.by%2F&targetUrlRules="
headers["Sec-Ch-Ua"] = """\"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24\""""
headers["User-Agent"] = "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Mobile Safari/537.36"
headers["X-Client-Version"] = "release-20240723-bk189939-a030a9fe2eb"
headers["Accept"] = "*/*"
headers["Accept-Encoding"] = "gzip, deflate, br, zstd"
headers["Accept-Language"] = "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7"
# headers["Cookie"] = "_pk_id.1.a4f6=81eeeca8e199b7de.1721732224.; _pk_ses.1.a4f6=1; intercom-device-id-dic5omcp=ba255091-b360-4554-8747-3c0da15b25eb; cf_clearance=fHlD1BXi1mzsPrmN1ebxed3715EBIMWB7nrx4vON1KM-1721732287-1.0.1.1-GWhUBz5tUPp4lsM5xQR70jKgHXxkVh1Nh8fkqrbcaV3FUS_loKmskt2JB1EdRjibR5astRNo5XUx1pa05r7TFQ; BSSESSID=ZrH5mssC1im2NzKLQBzgKhXvFmS8yel7%2BpW2EcLs; kd-24e6f3799813e156=ManT%2BgWannCZIteJ%2BndoRcFfNxWHbOkXMzuD2OCAiibdIjWWWCD35D6gq7RnbALuHtgTnL54CANd6uzYUg; intercom-session-dic5omcp=ZERCMVNHZGx0Y1MrR0FEZnVlN3pyRVhtVE9ycVZKaHRZTHNkVUlZcjNxTmlkalZHWUVGWE9Mam8rMlVXT0kyWi0taXVWb2xuS3pyY2VOaDc1UE1uRUxiUT09--4b526610a74d212f86ff2d4af4a078bf1582e1eb; __cflb=0H28vHpvobBxLDNMFZkN1HTsRtVGgKXW3bXqfDSYJn8; __cf_bm=oZb_qAUG5vKAhuhhabybAIEKXQBY.dJ5z3ZUABeU2HU-1721733738-1.0.1.1-2bN7efs0UMHDtfj.A_uxNOF9xmQuo0L.t3egF8Yf4.pMMB49wc9CZMsItV4saLF3dk4Zu6lhE2TqOHs.eFQ1LQ"
print(headers)
# print(data)
res = requests.get(url,
                #    data=json.dumps(payload),
                   cookies=jar, 
                   headers=headers)
if res.status_code == 200:
    data = res.json()  # Распарсить JSON-ответ
    
    # Сохранить JSON-ответ в файл
    with open('response.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
else:
    print(f"Request failed with status code: {res.status_code}")

if data:
    # Преобразование JSON данных в DataFrame
    df = pd.DataFrame(data['rows'])

    # Сохранение DataFrame в CSV файл
    df.to_csv('data.csv', index=False, encoding='utf-8')

    print("Data has been saved to data.csv")
else:
    print("No data to save")
print(res)