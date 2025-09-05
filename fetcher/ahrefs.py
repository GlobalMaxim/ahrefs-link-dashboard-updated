import aiohttp
import cfscrape
from fetcher.base import BaseFetcher
import pandas as pd
from time import sleep
import numpy as np
import requests
from dateutil.relativedelta import relativedelta
from requests.cookies import RequestsCookieJar
from datetime import datetime
from typing import Literal
import json
import shutil
import os
import asyncio
from xlsxwriter.worksheet import Worksheet
from datetime import timedelta
import cloudscraper

from fetcher.DataForSeo import DataForSeo
from io import StringIO

class InvalidCookiesException(Exception):
        pass
class AhrefsFetcher(BaseFetcher):
    def __init__(self, 
                first_layer_links: list
                ,root_folder
                ,mode
                ,topicals
                ,branded
                ,exact
                ,partial
                ,generic
                ,spam
                ,cluster
                ,submits
                ,cookies
                ,seo_login
                ,seo_pass
                ,check_indexing_only
                ,user_agent
                # ,sec_ch_ua
                ,headers
                , **kwargs):
        self.first_layer_links = first_layer_links
        self.root_folder = root_folder
        self.mode = mode
        self.topicals = topicals
        self.branded = branded
        self.exact = exact
        self.partial = partial
        self.generic = generic
        self.spam = spam
        self.submits = submits
        self.cluster = cluster
        self.cookies = cookies
        self.kwargs = kwargs
        self.seo_login = seo_login
        self.seo_pass = seo_pass
        self.check_indexing_only = check_indexing_only
        self.error_links = []
        self.user_agent=user_agent
        # self.sec_ch_ua=sec_ch_ua
        self.headers = headers
        self._session = requests.Session()

    def fetch(self):

        try:
            for domain in self.first_layer_links:
                first_layer_link = domain['URL']
                parent_link = domain['Links']
                self.create_base_dirs(first_layer_link, self.mode, self.root_folder)
                try:
                    self.get_links(first_layer_link, first_layer_link, self.root_folder, self.mode)
                    self.concat_files_in_folder(first_layer_link, self.mode, first_layer_link, self.root_folder)
                    if not pd.isna(parent_link):
                        self.join_files_by_parent_link(self.root_folder, first_layer_link, parent_link)
                    print(f"Crawling {first_layer_link} was finished")
                except InvalidCookiesException:
                    raise InvalidCookiesException
                except:
                    self.error_links.append(first_layer_link)
                    continue
            return self.error_links
        except InvalidCookiesException:
            raise InvalidCookiesException
        
    def save_to_file(self, *args, **kwargs):
        pass

    def get_links(self, link, base_url, root_folder, mode):
        backlinks_data_df = self.make_request(link, mode, 'backlink')
        self.get_and_save_file_to_correct_directory(backlinks_data_df, mode, base_url, mode, root_folder)
    
    def make_request(self, link: str, mode: str, request_type: Literal['backlink']) -> pd.DataFrame | None:
        try:
            # sleep(30)
            link = link.replace('http://', '').replace('https://', '')
            since_date = (datetime.today() - relativedelta(months=1)).strftime('%Y-%m-%d')
            if mode == "path":
                mode = "prefix"
            # with open(self.cookies_file) as f:
            #     cookie = json.load(f)
            # headers = {}
            # cookies = {}
            # for item in cookie:
            #     cookies[item['name']] = item['value']
            # jar = RequestsCookieJar()
            # for k, v in cookies.items():
            #     jar.set(k, v)

            # headers['Priority'] = "u=1, i"
            # headers["Sec-Ch-Ua"] = self.sec_ch_ua # """\"Chromium";v="128", "Not;A=Brand";v="24", "Google Chrome";v="128\""""
            # headers["User-Agent"] = self.user_agent # "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
            # headers["Accept"] = "*/*"
            # headers["Accept-Encoding"] = "gzip, deflate, br, zstd"
            # headers["Accept-Language"] = "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7"
            offset = 0
            batch_size = 500
            

            df = pd.DataFrame()
            while True:
                sleep(2)
                url = f"https://app.ahrefs.com/v4/seBacklinksExport"
                _input = {
                    "best_links_filter":"showAll",
                    "params":{
                        "timeout":None,
                        "shape":[
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","id"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","url","URL"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","similarity hash"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","domain name","root domain hash"]}]},
                            {"f":["Agg",["Count",{"m":"None","f":["Backlink","source","link","id"]}]]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","page","title"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","url","tkLinkContext input"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","page","languages"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","page","powered by"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","type"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","crawl","redirect code"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","first seen"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","lost deindexed","lost reason"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","deindexed","drop reason"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","crawl","HTTP code"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","discovered status"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","page","author"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","is dofollow"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","is nofollow"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","is UGC"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","is sponsored"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","is content"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","domain","DR"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","domain","search","traffic"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","domain","search","positions"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","domain name","is root"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","domain name","root name"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","search","traffic"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","search","positions"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","page","external links"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","links","ur"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","last visited"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","links","ref domains"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","page","links","linked domains"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","left snippet"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","anchor"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link info","right snippet"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","target","url","URL"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","target","url","tkLinkContext input"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","JS crawl"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","HTTP crawl"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","redirect chain","kind"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","redirect chain","URL"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","redirect chain","tkLinkContext_input"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","lost deindexed","broken redirect source"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","lost deindexed","broken redirect new target"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","lost deindexed","broken redirect reason"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","last seen"]}]},
                            {"f":["Direct",{"m":"None","f":["Backlink","source","link","link crawl","last discovered"]}]}
                        ],
                        "drop_for_report__order_by":[
                            ["Desc",["Direct",{"m":"None","f":["Backlink","source","page","search","traffic"]}]],
                            ["Desc",["Direct",{"m":"None","f":["Backlink","source","page","links","ur"]}]]],
                        "drop_for_report__offset":offset,
                        "drop_for_report__size":batch_size,
                        "filter":None
                    },
                    "se_params":{
                        "multiTarget":[
                            "Single",
                            {"protocol":"both","mode":mode,"target":link}
                            ],
                        "protocol":"both",
                        "mode":mode,
                        "target":link,
                        "since":None,
                        "history_mode":"Live"
                    },
                    "aggregation":"OneLinkPerDomain"
                }
                # res  = requests.get(url=url, cookies=self.cookies, headers=self.headers, params={'input': json.dumps(_input), 'mode': "csv-utf8"})
                scraper = cloudscraper.create_scraper(browser={'custom': 'chrome'}, delay=10)
                res = scraper.get(
                    url,
                    params={'input': json.dumps(_input), 'mode': "csv-utf8"},
                    headers=self.headers,
                    cookies=self.cookies
                )
                if res.status_code == 200:
                    data =  res.content.decode('utf-8')
                    if '["Error","SeExportRowsPerReportLimitReached"]' not in data:
                        res_df = pd.read_csv(StringIO(data))
                    else:
                        return df
                        
                    df = pd.concat([df, res_df], ignore_index=True)

                    if res_df.shape[0] == batch_size:
                        offset += batch_size
                    else:
                        if df.empty:
                            df = pd.DataFrame(columns=["Referring page title","Referring page URL","Language","Platform","Referring page HTTP code","Domain rating","UR","Domain traffic","Referring domains","Linked domains","External links","Page traffic","Keywords","Target URL","Left context","Anchor","Right context","Redirect Chain URLs","Redirect Chain status codes","Type","Content","Nofollow","UGC","Sponsored","Rendered","Raw","Lost status","Drop reason","Discovered status","First seen","Last seen","Lost","Author","Links in group"])
                        return df
                else:
                    print(res.status_code)
                    print(res.content)
                    print(res.text)
                    raise InvalidCookiesException
        except InvalidCookiesException:
            raise InvalidCookiesException
        except Exception as ex:
            print(ex)

    def create_base_dirs(self, link, mode, root_folder: str = 'downloads'):
        _link = link.replace('http://', '').replace('https://', '').replace('/','_')
        os.makedirs(os.path.join(os.getcwd(), root_folder, _link, mode), exist_ok=True)
        os.makedirs(os.path.join(os.getcwd(), root_folder,_link, 'result'), exist_ok=True)

    def get_and_save_file_to_correct_directory(self, df: pd.DataFrame, type: Literal["exact", "subdomains", "path"], base_url: str,mode, root_folder: str = 'downloads') -> None | str:
        """
        Moves last downloaded file to the correct directory;\n
        Returns path of file;\n
        If file path is "exact, subdomains" - it will we renamed to domain name.
        """
        _base_url = base_url.replace('http://', '').replace('https://', '').replace('/','_')
        
        base_download_path = os.path.join(os.getcwd(), root_folder)
        try:
            file_path = os.path.join(base_download_path, _base_url, mode, f"{_base_url}.csv")
            if type == mode:
                df.to_csv(file_path, sep='\t', index=False)
        except:
            raise FileNotFoundError()
        
        return file_path
    
    def get_urls_from_file(self, file_path) -> list:
        try:
            df = pd.read_csv(filepath_or_buffer=file_path, sep="\t", engine='python', index_col=False, iterator=True, chunksize=1000)
            df = pd.concat(df, ignore_index=True)
            urls = df['Referring page URL'].tolist()
            urls = [url for url in urls if url.startswith(('http://', 'https://', 'www.')) and '?' not in url]
            return urls
        except Exception as ex:
            print(ex)
            return []
        
    def concat_files_in_folder(self, file_name: str, type: Literal["exact", "subdomains", "path"], base_url: str, root_folder: str = 'downloads'):
        _base_url = base_url.replace('http://', '').replace('https://', '').replace('/','_')
        _file_name = file_name.replace('http://', '').replace('https://', '').replace('/','_')
        base_path = os.path.join(os.getcwd(), root_folder,_base_url, type)
        files = [file for file in os.listdir(base_path) 
            if os.path.isfile(os.path.join(base_path, file))]
        paths = [os.path.join(base_path, basename) for basename in files]
        all_data_frames = []
        for file in paths:
            df = pd.read_csv(filepath_or_buffer=file, encoding='utf-8', sep="\t", engine='python', index_col=False, iterator=True, chunksize=1000)
            df = pd.concat(df, ignore_index=True)
            if df.empty:
                continue
            all_data_frames.append(df)

        print(f"file_name={file_name}, type={type}, base_url={base_url}, root_folder={root_folder}")

        file_path = os.path.join(os.getcwd(), root_folder, _base_url, 'result', f'{_file_name}.xlsx')
        if not os.path.exists(os.path.dirname(file_path)):
            os.makedirs(os.path.dirname(file_path))

        if all_data_frames:
            all_data = pd.concat(all_data_frames)
            print(all_data.shape)
            print(all_data)
            all_data = all_data.drop_duplicates(subset='Referring page URL', keep="last")
        else:
            all_data = pd.DataFrame()
        try: 
            all_data.to_excel(file_path)
        except Exception as ex:
            print(ex)
            print(f'Empty data in folder: file_name={file_name}, type={type}, base_url={base_url}, root_folder={root_folder}')
        
    def join_files_by_parent_link(self, root_folder, child_link, parent_link):
        base_path = os.path.join(os.getcwd(),root_folder)
        _child_link = child_link.replace('http://', '').replace('https://', '').replace('/','_')
        _parent_link = parent_link.replace('http://', '').replace('https://', '').replace('/','_')
        os.makedirs(os.path.join(base_path, _parent_link), exist_ok=True)
        child_dirs = [_dir for _dir in os.listdir(os.path.join(base_path, _child_link)) 
                      if os.path.isdir(os.path.join(base_path, _child_link, _dir))]
        for _child_dir in child_dirs:
            child_files = [_file for _file in os.listdir(os.path.join(base_path, _child_link, _child_dir)) 
                if os.path.isdir(os.path.join(base_path, _child_link,_child_dir))]
            for child_file in child_files:
                child_file_path = os.path.join(base_path, _child_link,_child_dir, child_file)
                parent_dir_path = os.path.join(base_path, _parent_link, _child_dir)
                if _child_dir == 'result':
                    try:
                        result_parent_file = [s for s in os.listdir(parent_dir_path) if '.xlsx' in s][0]
                    except FileNotFoundError:
                        empty_df = pd.DataFrame()
                        os.makedirs(parent_dir_path, exist_ok=True)
                        empty_df.to_excel(os.path.join(parent_dir_path, f'{_parent_link}.xlsx'), index=False)
                        result_parent_file = f'{_parent_link}.xlsx'
                    result_parent_file_path = os.path.join(parent_dir_path, result_parent_file)
                    df_parent = pd.read_excel(io=result_parent_file_path, index_col=[0])
                    df_child = pd.read_excel(io=child_file_path, index_col=[0])
                    new_df = pd.concat([df_parent, df_child], ignore_index=True)
                    all_data = new_df.drop_duplicates(subset='Referring page URL', keep="last")
                    result_parent_file_path = os.path.join(parent_dir_path, str(result_parent_file))
                    all_data.to_excel(result_parent_file_path, index=True)
                else:
                    os.makedirs(parent_dir_path, exist_ok=True)
                    if not os.path.exists(os.path.join(parent_dir_path, os.path.basename(child_file_path))) or not os.path.samefile(child_file_path, os.path.join(parent_dir_path, os.path.basename(child_file_path))):
                        shutil.copy(child_file_path, parent_dir_path)
        if _child_link != _parent_link:
            shutil.rmtree(os.path.join(base_path, _child_link), ignore_errors=True)

    pd.options.mode.chained_assignment = None  # default='warn'

    def make_analyzer(self, _domains, calculate_data_for_seo=True):
        self.analyzer(self.error_links, _domains, calculate_data_for_seo)

    def analyzer(self, error_links: list, domains: list[str], calculate_data_for_seo = False):
        files = self.get_files_from_directory(self.root_folder)
        calculated_data = []
        checked_domains = []
        branded_dfs, exact_dfs, phrase_dfs, partial_dfs, other_dfs, spam_dfs, submits_dfs  = [], [], [], [], [], [], []
        for file in files:
            file_name = self.get_file_name(file)
            df = self.create_df_from_file(file)
            if df.empty:
                continue
            # _file = file.split('\\')[-1][:-5].replace('www.', '')
            _file = file.split('/')[-1][:-5].replace('www.', '')
            __domain = ''
            for domain in domains:
                _domain = domain.replace('http://','').replace('https://','').replace('/', '_').replace('www.', '')
                if _domain in _file:
                    __domain = domain
                    checked_domains.append(domain)
            
            aggregated_data, branded_df, exact_df, phrase_df, partial_df, other_df, spam_df, submits_df = self.calculate_data(df, __domain, file_name, self.topicals, self.branded, self.exact, self.partial, self.generic, self.spam, self.submits, calculate_data_for_seo)
            branded_dfs.append(branded_df) if not branded_df.empty else None
            exact_dfs.append(exact_df) if not exact_df.empty else None
            phrase_dfs.append(phrase_df) if not phrase_df.empty else None
            partial_dfs.append(partial_df) if not partial_df.empty else None
            other_dfs.append(other_df) if not other_df.empty else None
            spam_dfs.append(spam_df) if not spam_df.empty else None
            submits_dfs.append(submits_df) if not submits_df.empty else None
            calculated_data.append(aggregated_data)

        df = pd.DataFrame(calculated_data)


        dashboard_df = self.calculate_dashboard(df, calculate_data_for_seo)

        zero_domains = list(set(domains) - set(checked_domains))
        empty_df = pd.DataFrame(zero_domains, columns=['__URL'])
        if len(error_links) > 0:
            columns = df.columns
            error_links_df = pd.DataFrame(columns=columns)
            error_links_df['__URL'] = error_links
            error_links_df = error_links_df.fillna("-")

            df = pd.concat([df, empty_df, error_links_df])
            df = df.fillna(0)
        
        writer = pd.ExcelWriter(f'{self.root_folder}/{self.cluster}.xlsx', engine='xlsxwriter')
        dashboard_df.to_excel(writer, sheet_name="Dashboard", startrow=1, index=False)
        df.to_excel(writer, sheet_name='Metrics', startrow=1, index=False)

        for df, worksheet in [(df, writer.sheets['Metrics']), (dashboard_df, writer.sheets['Dashboard'])]:
            self.split_headers_for_subheaders(df, worksheet)

        pd.concat(branded_dfs if branded_dfs else [pd.DataFrame(columns=['Anchor'])]).drop_duplicates(subset='Anchor')['Anchor'].to_excel(writer, sheet_name='Branded', startrow=0, index=False)
        pd.concat(exact_dfs if exact_dfs else [pd.DataFrame(columns=['Anchor'])]).drop_duplicates(subset='Anchor')['Anchor'].to_excel(writer, sheet_name='Exact', startrow=0, index=False)
        pd.concat(phrase_dfs if phrase_dfs else [pd.DataFrame(columns=['Anchor'])]).drop_duplicates(subset='Anchor')['Anchor'].to_excel(writer, sheet_name='Phrase', startrow=0, index=False) 
        pd.concat(partial_dfs if partial_dfs else [pd.DataFrame(columns=['Anchor'])]).drop_duplicates(subset='Anchor')['Anchor'].to_excel(writer, sheet_name='Partial', startrow=0, index=False)
        pd.concat(other_dfs if other_dfs else [pd.DataFrame(columns=['Anchor'])]).drop_duplicates(subset='Anchor')['Anchor'].to_excel(writer, sheet_name='Other', startrow=0, index=False) 
        pd.concat(spam_dfs if spam_dfs else [pd.DataFrame(columns=["Referring page URL",'Anchor'])]).drop_duplicates(subset=["Referring page URL", 'Anchor'])[["Referring page URL", 'Anchor']].to_excel(writer, sheet_name='Spam', startrow=0, index=False) 
        pd.concat(submits_dfs if submits_dfs else [pd.DataFrame(columns=["Referring page URL",'Anchor'])]).drop_duplicates(subset=["Referring page URL", 'Anchor'])[["Referring page URL", 'Anchor']].to_excel(writer, sheet_name='Submit', startrow=0, index=False) 
        
        writer.close()

    def split_headers_for_subheaders(self, df: pd.DataFrame, worksheet: Worksheet):
        text = ''
        _index = 0
        for index, column in enumerate(df.columns):
            header_name, column_name = column.split('__')
            if header_name != text:
                worksheet.write(0, _index, text)
                _index = index
                text = header_name
            
            worksheet.write(1, index, column_name)
        if not df.empty:
            worksheet.write(0, index-(index - _index), header_name)

    def calculate_dashboard(self, df: pd.DataFrame, calculate_data_for_seo):
        # calculate_data_for_seo = True

        df = df[~df['__URL'].isin(self.check_indexing_only)] if not df.empty else pd.DataFrame()

        dashboard = {}

        dashboard['Link Types__Cluster'] = self.cluster
        dashboard['Link Types__Total'] = round((df['Referring domains__Total'].median() * 1.6 / df['Referring domains__Total Indexed, %'].median() if calculate_data_for_seo and df['Referring domains__Total Indexed, %'].sum() != 0 else df['Referring domains__Total'].median() * 1.6), 2) if not df.empty else 0
        dashboard['Link Types__Dofollow'] = round((df['Referring domains__Dofollow'].median() * 1.6 / df['Referring domains__Dofollow Indexed, %'].median() if calculate_data_for_seo and df['Referring domains__Dofollow Indexed, %'].sum() != 0 else df['Referring domains__Dofollow'].median() * 1.6), 2) if not df.empty else 0
        dashboard['Link Types__Homepage'] = round((df['Backlink type__Homepage'].median() * 1.6 / df['Backlink type__Homepage Indexed, %'].median() if calculate_data_for_seo and df['Backlink type__Homepage Indexed, %'].sum() != 0 else df['Backlink type__Homepage'].median() * 1.6), 2) if not df.empty else 0
        dashboard['Link Types__Text links'] = round((df['Backlink type__Text links'].median() * 1.6 / df['Backlink type__Text links Indexed, %'].median() if calculate_data_for_seo and df['Backlink type__Text links Indexed, %'].sum() != 0 else df['Backlink type__Text links'].median() * 1.6), 2) if not df.empty else 0
        dashboard['Link Types__Guest Post'] = round((df['Backlink type__Guest Post'].median() * 1.6 / df['Backlink type__Guest Post Indexed, %'].median() if calculate_data_for_seo and df['Backlink type__Guest Post Indexed, %'].sum() != 0 else df['Backlink type__Guest Post'].median() * 1.6), 2) if not df.empty else 0
        dashboard['Link Types__Spam'] = round((df['Backlink type__Spam'].median() * 1.6 / df['Backlink type__Spam Indexed, %'].median() if calculate_data_for_seo and df['Backlink type__Spam Indexed, %'].sum() != 0 else df['Backlink type__Spam'].median() * 1.6), 2) if not df.empty else 0
        dashboard['Link Types__Submits'] = round((df['Backlink type__Submits'].median() * 1.6 / df['Backlink type__Submits Indexed, %'].median() if calculate_data_for_seo and df['Backlink type__Submits Indexed, %'].sum() != 0 else df['Backlink type__Submits'].median() * 1.6), 2) if not df.empty else 0
        dashboard['Link Types__Other'] = round((df['Backlink type__Other'].median() * 1.6 / df['Backlink type__Other Indexed, %'].median() if calculate_data_for_seo and df['Backlink type__Other Indexed, %'].sum() != 0 else df['Backlink type__Other'].median() * 1.6), 2) if not df.empty else 0

        dashboard['Anchors__Branded, %'] = round(df['Anchor type__Branded, %'].median(), 2) if not df.empty else 0
        dashboard['Anchors__Naked, %'] = round(df['Anchor type__Naked, %'].median(), 2) if not df.empty else 0
        dashboard['Anchors__Generic, %'] = round(df['Anchor type__Generic, %'].median(), 2) if not df.empty else 0
        dashboard['Anchors__Exact, %'] = round(df['Anchor type__Exact, %'].median(), 2) if not df.empty else 0
        dashboard['Anchors__Phrase, %'] = round(df['Anchor type__Phrase, %'].median(), 2) if not df.empty else 0
        dashboard['Anchors__Partial, %'] = round(df['Anchor type__Partial, %'].median(), 2) if not df.empty else 0
        dashboard['Anchors__Empty, %'] = round(df['Anchor type__Empty, %'].median(), 2) if not df.empty else 0
        dashboard['Anchors__Other, %'] = round(df['Anchor type__Other, %'].median(), 2) if not df.empty else 0

        backlinks_homepage_columns = df.loc[:, df.columns[df.columns.str.startswith('Backlinks velocity') & df.columns.str.endswith('Homepage')]].values.flatten() if not df.empty else ""
        dashboard['Backlink Velocity__Homepage'] = pd.Series(backlinks_homepage_columns).quantile(0.75) if not df.empty else 0

        backlinks_inner_page_content_columns = df.loc[:, df.columns[df.columns.str.startswith('Backlinks velocity') & df.columns.str.endswith('Text links')]].values.flatten() if not df.empty else ""
        dashboard['Backlink Velocity__Text links'] = pd.Series(backlinks_inner_page_content_columns).quantile(0.75) if not df.empty else 0

        backlinks_guest_posts_columns = df.loc[:, df.columns[df.columns.str.startswith('Backlinks velocity') & df.columns.str.endswith('Guest Post')]].values.flatten() if not df.empty else ""
        dashboard['Backlink Velocity__Guest Posts'] = pd.Series(backlinks_guest_posts_columns).quantile(0.75) if not df.empty else 0

        backlinks_submits_columns = df.loc[:, df.columns[df.columns.str.startswith('Backlinks velocity') & df.columns.str.endswith('Submits')]].values.flatten() if not df.empty else ""
        dashboard['Backlink Velocity__Submits'] = pd.Series(backlinks_submits_columns).quantile(0.75) if not df.empty else 0

        backlinks_other_columns = df.loc[:, df.columns[df.columns.str.startswith('Backlinks velocity') & df.columns.str.endswith('Other')]].values.flatten() if not df.empty else ""
        dashboard['Backlink Velocity__Other'] = pd.Series(backlinks_other_columns).quantile(0.75) if not df.empty else 0

        dashboard_df = pd.DataFrame([dashboard])
        return dashboard_df
    
    def get_file_name(self, file: str):
        return file.split('/')[-1].replace('.xlsx', '')


    def get_files_from_directory(self, root_folder: str ='downloads'):
        base_path = os.path.join(os.getcwd(),root_folder)
        dirs  = [file for file in os.listdir(os.path.join(os.getcwd(),root_folder)) 
            if os.path.isdir(os.path.join(base_path, file))]
        urls_path = []
        for url in dirs:
            try:
                base_url_path = os.listdir(os.path.join(os.getcwd(), root_folder, url, 'result'))
                for file in base_url_path:
                    urls_path.append(os.path.join(os.getcwd(),root_folder, url,'result', file))
            except:
                print(f'FileNotFoundError: [WinError 3] Системе не удается найти указанный путь: root_folder - {root_folder}, url - {url}')
        return urls_path

    def create_df_from_file(self, file):
        df = pd.read_excel(file, 'Sheet1')
        if df.empty:
            return df 
        if drop_columns:=[c for c in df.columns if 'Unnamed' in c] :
            df = df.drop(columns=drop_columns)
        df['First seen'] = pd.to_datetime(df['First seen'])
        df = df.replace(np.nan,'',regex=True)
        return df

    def _remove_rows(self, main_df: pd.DataFrame, additional_df: pd.DataFrame) -> pd.DataFrame:
        if main_df.empty:
            return main_df
        merged = main_df.merge(additional_df, on=main_df.columns.tolist(), how='left', indicator=True)
        result_df = merged[merged['_merge'] == 'left_only']
        result_df = result_df.drop(columns=['_merge'])
        if result_df.empty: 
            return pd.DataFrame(columns=additional_df.columns)
        return result_df

    def backlinks_velocity(self, df: pd.DataFrame, spam, submits, prefix: str='') -> dict:
        '''
        Homepage	
        Text links
        Guest Post, %
        Spam
        Submits
        Other
        Total 
        '''
        homepage = df[df['Referring page URL'].str.count(r'^((?:https?:\/\/)?(?:[^@\n]+@)?(?:www\.)?[^:\/\n?]+\/?)$')>0]
        inner_page_content = df.loc[(df['Nofollow']== False) & (df['UGC'] == False) & (df["Sponsored"] == False) & (df["Type"] == "text") & (df["Content"] == True)]
        inner_page_content_with_domain_traffic = df.loc[(df['Nofollow']== False) & (df['UGC'] == False) & (df["Sponsored"] == False) & (df["Type"] == "text") & (df["Content"] == True) & (df["Domain rating"] > 10) & (df["Domain traffic"] > 1000)]
        spam_df = df[df['Referring page URL'].apply(lambda url: any(spam_el in url for spam_el in spam))] if not df[df['Referring page URL'].apply(lambda url: any(spam_el in url for spam_el in spam))].empty else pd.DataFrame(columns=df.columns).astype(df.dtypes.to_dict())
        submits_df = df[df['Referring page URL'].apply(lambda url: any(submits_el in url for submits_el in submits))] if not df[df['Referring page URL'].apply(lambda url: any(submits_el in url for submits_el in submits))].empty else pd.DataFrame(columns=df.columns).astype(df.dtypes.to_dict())
        
        data = {}
        data["Total"] = df.shape[0]
        data['Homepage'] = homepage.shape[0]
        data["Text links"] = inner_page_content.shape[0]
        data["Guest Post"] = inner_page_content_with_domain_traffic.shape[0]
        data["Spam"] = spam_df.shape[0]
        data["Submits"] = submits_df.shape[0]

        df_without_homepages = self._remove_rows(df, homepage)
        df_without_homepages_and_inner_page_content = self._remove_rows(df_without_homepages, inner_page_content)
        df_without_homepages_and_inner_page_content_and_inner_page_content_with_domain_traffic = self._remove_rows(df_without_homepages_and_inner_page_content, inner_page_content_with_domain_traffic)
        df_without_homepages_and_inner_page_content_and_inner_page_content_with_domain_traffic_and_spam = self._remove_rows(df_without_homepages_and_inner_page_content_and_inner_page_content_with_domain_traffic, spam_df)
        df_without_homepages_and_inner_page_content_and_inner_page_content_with_domain_traffic_and_spam_and_submits = self._remove_rows(df_without_homepages_and_inner_page_content_and_inner_page_content_with_domain_traffic_and_spam, submits_df)

        data['Other'] = df_without_homepages_and_inner_page_content_and_inner_page_content_with_domain_traffic_and_spam_and_submits.shape[0]
        # data['Other, %'] = data['Other'] / data["Total"]  if data["Total"] else 0
        
        data = {f"{prefix}__{key}": value for key, value in data.items()}
        return data

    def calculate_anchor_types(self, _domain: str, df: pd.DataFrame, branded: pd.DataFrame, exact: pd.DataFrame, partial: pd.DataFrame, generic: pd.DataFrame, return_anchor_dfs: bool=False) -> dict: 
        '''
        Branded	
        Branded, %
        Naked
        Naked, %
        Generic
        Generic, %
        Partial	
        Partial, %
        Phrase
        Phrase, %
        Exact
        Exact, %
        Empty
        Empty, %
        Other
        Other, %
        '''
        data = {}
        df['Anchor'] = df['Anchor'].apply(str. lower)
        brandeds_df = df[df['Anchor'].str.lower().isin(branded['Branded'].str.lower())]
        data['Branded'] = brandeds_df.shape[0]
        data['Branded, %'] =  round(data['Branded'] / df.shape[0], 2) if df.shape[0] else 0

        df_without_brandeds = self._remove_rows(df, brandeds_df)

        nacked_df: df = df[df['Anchor'].str.contains('|'.join(['http']), case=False, regex=True)==True]
        data['Naked'] = nacked_df.shape[0]
        data['Naked, %'] =  round(data['Naked'] / df.shape[0], 2)  if df.shape[0] else 0

        df_without_brandeds_and_naked = self._remove_rows(df_without_brandeds, nacked_df)

        # old 
        # generic_re = '|'.join(generic['Generic'].tolist()).replace('^', '\^').replace('$', '\$').replace('.', '\.').replace('?', '\?').replace('*', '\*').replace('+', '\+').replace('[', '\[').replace(']', '\]').replace('(','\(').replace(')','\)')
        # generic_df: df = df_without_brandeds_and_naked[df_without_brandeds_and_naked['Anchor'].str.contains(generic_re, case=False, regex=True)==True]
        generic_df = df_without_brandeds_and_naked[df_without_brandeds_and_naked['Anchor'].isin(generic['Generic'].tolist())]
        data['Generic'] = generic_df.shape[0]
        data['Generic, %'] =  round(data['Generic'] / df.shape[0], 2)  if df.shape[0] else 0

        df_without_brandeds_and_naked_and_generic = self._remove_rows(df_without_brandeds_and_naked, generic_df)

        df_only_exact = df_without_brandeds_and_naked_and_generic[df_without_brandeds_and_naked_and_generic['Anchor'].isin(exact['Exact'].tolist())]
        data['Exact'] = df_only_exact.shape[0]
        data['Exact, %'] =  round(data['Exact'] / df.shape[0], 2)  if df.shape[0] else 0

        df_without_brandeds_and_naked_and_generic_and_only_exact = self._remove_rows(df_without_brandeds_and_naked_and_generic, df_only_exact)

        exect_re = '|'.join(map(str, exact['Exact'].tolist())).replace('^', '\^').replace('$', '\$').replace('.', '\.').replace('?', '\?').replace('*', '\*').replace('+', '\+').replace('[', '\[').replace(']', '\]').replace('(','\(').replace(')','\)')
        phrase_df = df_without_brandeds_and_naked_and_generic_and_only_exact[df_without_brandeds_and_naked_and_generic_and_only_exact['Anchor'].str.contains(exect_re, case=False, regex=True)==True]
        data['Phrase'] = phrase_df.shape[0]
        data['Phrase, %'] =  round(data['Phrase'] / df.shape[0], 2)  if df.shape[0] else 0

        df_without_brandeds_and_naked_and_generic_and_only_exact_and_phrase = self._remove_rows(df_without_brandeds_and_naked_and_generic_and_only_exact, phrase_df)

        partial_df = df_without_brandeds_and_naked_and_generic_and_only_exact_and_phrase[df_without_brandeds_and_naked_and_generic_and_only_exact_and_phrase['Anchor'].isin(partial['Partial'].tolist())]
        data['Partial'] = partial_df.shape[0]
        data['Partial, %'] =  round(data['Partial'] / df.shape[0], 2) if df.shape[0] else 0

        df_without_brandeds_and_naked_and_generic_and_only_exact_and_phrase_and_partitial = self._remove_rows(df_without_brandeds_and_naked_and_generic_and_only_exact_and_phrase, partial_df)

        empty_df = df.loc[df['Anchor'] == '']
        data['Empty'] = empty_df.shape[0]
        data['Empty, %'] =  round(data['Empty'] / df.shape[0], 2)  if df.shape[0] else 0
        
        other_df = self._remove_rows(self._remove_rows(self._remove_rows(self._remove_rows(df_without_brandeds_and_naked_and_generic_and_only_exact_and_phrase_and_partitial, partial_df), nacked_df), generic_df), empty_df)
        
        data['Other'] = other_df.shape[0]
        # data['Other'] = df.shape[0] - data['Empty'] - data['Naked'] - data['Generic'] - data['Phrase'] - data['Partial'] - data['Exact'] - data['Branded partial'] - data['Branded exact'] - data['Branded']
        data['Other, %'] =  round(data['Other'] / df.shape[0], 2) if df.shape[0] else 0
        if return_anchor_dfs:
            all_branded_df = pd.concat([brandeds_df])
            return data, (all_branded_df, df_only_exact, phrase_df, partial_df, other_df)
        return data

    

    def count_indexed_urls(self, df: pd.DataFrame, df_with_indexes: pd.DataFrame) -> int:
        if df_with_indexes.empty or df.empty:
            return 0
        merged_df = pd.merge(df, df_with_indexes, on='Referring page URL', how='inner')

        indexed_df = merged_df[merged_df['is_indexed'] == 1]

        count_indexed = indexed_df.shape[0]
        return count_indexed
            


    def count_grouped_by_field(self, df: pd.DataFrame, field: str) -> pd.DataFrame:
        agregated_df = df[field].replace('', 'empty').to_frame()
        # print(type(languages_df))
        agregated_df = agregated_df[field].value_counts().reset_index()
        agregated_df.columns = [field, 'counts']

        # Get counts of each unique language and sort them in descending order
        agregated_df = agregated_df.sort_values(by='counts', ascending=False)

        # Group by count and aggregate languages
        agregated_df = agregated_df.groupby('counts')[field].agg(lambda x: ', '.join(x)).reset_index()

        # Calculate total count
        total_count = df.shape[0]

        # Calculate percentage
        agregated_df['percentage'] = agregated_df['counts'] / total_count if df.shape[0] else 0
        agregated_df = agregated_df.sort_values(by='counts', ascending=False)

        # Create the final DataFrame
        agregated_df = pd.DataFrame({field: agregated_df[field].head(3), 'counts': agregated_df['counts'].head(3), 'percentage': agregated_df['percentage'].head(3)})

        # Fill NaN values if there are less than three records
        if len(agregated_df) < 3:
            for i in range(3 - len(agregated_df)):
                agregated_df = pd.concat([agregated_df, pd.DataFrame([['-'] * len(agregated_df.columns)], columns=agregated_df.columns)], ignore_index=True)
                # agregated_df = agregated_df.append(), ignore_index=True)
        return agregated_df


    def calculate_data(self, df: pd.DataFrame, _domain:str,  file_name: str, topicals: pd.DataFrame, branded: pd.DataFrame, exact: pd.DataFrame, partial: pd.DataFrame, generic: pd.DataFrame, spam: pd.DataFrame, submits: pd.DataFrame, calculate_data_for_seo) -> dict:
        
        aggregated_data = {}
        if calculate_data_for_seo and self.seo_login and self.seo_pass:
            data_for_seo = DataForSeo(first_layer_links=df, root_folder=self.root_folder, cluster=self.cluster,seo_login= self.seo_login,seo_pass= self.seo_pass)
            df_with_indexes = data_for_seo.fetch()
        else:
            df_with_indexes = pd.DataFrame(columns=['Referring page URL', 'is_indexed'])
        # Reffering Domains
        aggregated_data["__URL"] = _domain
        aggregated_data["Referring domains__Total"] = df.shape[0]
        aggregated_data["Referring domains__Total Indexed"] = self.count_indexed_urls(df, df_with_indexes)
        aggregated_data["Referring domains__Total Indexed, %"] = round(aggregated_data["Referring domains__Total Indexed"] / aggregated_data['Referring domains__Total'], 2) if aggregated_data['Referring domains__Total'] else 0

        dofollow_df = df.loc[(df['Nofollow']== False) & (df['UGC'] == False) & (df["Sponsored"] == False)]
        aggregated_data["Referring domains__Dofollow"] = dofollow_df.shape[0]
        aggregated_data['Referring domains__Dofollow, %'] = round(aggregated_data["Referring domains__Dofollow"] / aggregated_data['Referring domains__Total'], 2) if aggregated_data['Referring domains__Total'] else 0
        aggregated_data["Referring domains__Dofollow Indexed"] = self.count_indexed_urls(dofollow_df, df_with_indexes)
        aggregated_data["Referring domains__Dofollow Indexed, %"] = round(aggregated_data["Referring domains__Dofollow Indexed"] / aggregated_data['Referring domains__Dofollow'], 2) if aggregated_data['Referring domains__Dofollow'] else 0

        start_date = pd.to_datetime(df['First seen']).min()
        current_date = pd.to_datetime(datetime.now())
        aggregated_data["Referring domains__Page Age"] = (current_date.year - start_date.year) * 12 + current_date.month - start_date.month

        # Backlink Type
        # df without spam rows

        spam_df = df[df['Referring page URL'].apply(lambda url: any(spam_el in url for spam_el in spam))]
        aggregated_data['Backlink type__Spam'] = spam_df.shape[0]
        aggregated_data['Backlink type__Spam, %'] = round(aggregated_data['Backlink type__Spam'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0
        aggregated_data["Backlink type__Spam Indexed"] = self.count_indexed_urls(spam_df, df_with_indexes)
        aggregated_data["Backlink type__Spam Indexed, %"] = round(aggregated_data["Backlink type__Spam Indexed"] / aggregated_data['Backlink type__Spam'], 2) if aggregated_data['Backlink type__Spam'] else 0


        df_without_spam = self._remove_rows(df, spam_df)

        # df without spam and submits rows

        submits_df = df_without_spam[df_without_spam['Referring page URL'].apply(lambda url: any(submits_el in url for submits_el in submits))]
        aggregated_data['Backlink type__Submits'] = submits_df.shape[0]
        aggregated_data['Backlink type__Submits, %'] = round(aggregated_data['Backlink type__Submits'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0
        aggregated_data["Backlink type__Submits Indexed"] = self.count_indexed_urls(submits_df, df_with_indexes)
        aggregated_data["Backlink type__Submits Indexed, %"] = round(aggregated_data["Backlink type__Submits Indexed"] / aggregated_data['Backlink type__Submits'], 2) if aggregated_data['Backlink type__Submits'] else 0
        try:
            df_without_spam_and_submits = self._remove_rows(df_without_spam, submits_df)
        except Exception as ex: 
            t = 1
        
        # 1 
        homepage = df_without_spam_and_submits[df_without_spam_and_submits['Referring page URL'].str.count(r'^((?:https?:\/\/)?(?:[^@\n]+@)?(?:www\.)?[^:\/\n?]+\/?)$')>0]
        aggregated_data['Backlink type__Homepage'] = homepage.shape[0]
        aggregated_data['Backlink type__Homepage, %'] = round(aggregated_data['Backlink type__Homepage'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0
        aggregated_data["Backlink type__Homepage Indexed"] = self.count_indexed_urls(homepage, df_with_indexes)
        aggregated_data["Backlink type__Homepage Indexed, %"] = round(aggregated_data["Backlink type__Homepage Indexed"] / aggregated_data['Backlink type__Homepage'], 2) if aggregated_data['Backlink type__Homepage'] else 0

        df_without_spam_and_submits_and_homepages = self._remove_rows(df_without_spam_and_submits, homepage)

        # 3
        inner_page_content = df_without_spam_and_submits_and_homepages.loc[(df_without_spam_and_submits_and_homepages['Nofollow']== False) & (df_without_spam_and_submits_and_homepages['UGC'] == False) & (df_without_spam_and_submits_and_homepages["Sponsored"] == False) & (df_without_spam_and_submits_and_homepages["Type"] == "text") & (df_without_spam_and_submits_and_homepages["Content"] == True)]
        inner_page_content_with_domain_traffic = df_without_spam_and_submits_and_homepages.loc[(df_without_spam_and_submits_and_homepages['Nofollow']== False) & (df_without_spam_and_submits_and_homepages['UGC'] == False) & (df_without_spam_and_submits_and_homepages["Sponsored"] == False) & (df_without_spam_and_submits_and_homepages["Type"] == "text") & (df_without_spam_and_submits_and_homepages["Content"] == True) & (df_without_spam_and_submits_and_homepages["Domain rating"] > 10) & (df_without_spam_and_submits_and_homepages["Domain traffic"] > 1000)]
        aggregated_data["Backlink type__Text links"] = inner_page_content.shape[0]
        aggregated_data['Backlink type__Text links, %'] = round(aggregated_data['Backlink type__Text links'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0
        aggregated_data["Backlink type__Text links Indexed"] = self.count_indexed_urls(inner_page_content, df_with_indexes)
        aggregated_data["Backlink type__Text links Indexed, %"] = round(aggregated_data["Backlink type__Text links Indexed"] / aggregated_data['Backlink type__Text links'], 2) if aggregated_data['Backlink type__Text links'] else 0
        
        aggregated_data["Backlink type__Guest Post"] = inner_page_content_with_domain_traffic.shape[0]
        aggregated_data['Backlink type__Guest Post, %'] = round(aggregated_data['Backlink type__Guest Post'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0
        aggregated_data["Backlink type__Guest Post Indexed"] = self.count_indexed_urls(inner_page_content_with_domain_traffic, df_with_indexes)
        aggregated_data["Backlink type__Guest Post Indexed, %"] = round(aggregated_data["Backlink type__Guest Post Indexed"] / aggregated_data['Backlink type__Guest Post'], 2) if aggregated_data['Backlink type__Guest Post'] else 0

        df_without_spam_and_submits_and_homepages_and_inner_page_content = self._remove_rows(df_without_spam_and_submits_and_homepages, inner_page_content)

        aggregated_data['Backlink type__Other'] = df_without_spam_and_submits_and_homepages_and_inner_page_content.shape[0]
        aggregated_data['Backlink type__Other, %'] = round(aggregated_data['Backlink type__Other'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0
        aggregated_data["Backlink type__Other Indexed"] = self.count_indexed_urls(df_without_spam_and_submits_and_homepages_and_inner_page_content, df_with_indexes)
        aggregated_data["Backlink type__Other Indexed, %"] = round(aggregated_data["Backlink type__Other Indexed"] / aggregated_data['Backlink type__Other'], 2) if aggregated_data['Backlink type__Other'] else 0
        
        # Topic
        # print(topicals)
        re_topicals = '|'.join(topicals['Topicals'].fillna("").astype(str).tolist()).replace('^', '\^').replace('$', '\$').replace('.', '\.').replace('?', '\?').replace('*', '\*').replace('+', '\+').replace('+', '\+').replace('[', '\[').replace(']', '\]').replace('(','\(').replace(')','\)')

        topical: df = df[df['Referring page title'].str.contains(re_topicals, case=False, regex=True)==True] 
        aggregated_data['Topical__Topical'] = topical.shape[0]
        aggregated_data['Topical__Topical, %'] = round(aggregated_data['Topical__Topical'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0
        
        en = df[df['Language'].str.contains('en')]
        aggregated_data['Topical__EN'] = en.shape[0]
        aggregated_data['Topical__EN, %'] = round(aggregated_data['Topical__EN'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0

        language_df = self.count_grouped_by_field(df, "Language")
        aggregated_data['Topical__Lang 1'] = language_df.iloc[0]['Language']
        aggregated_data['Topical__Lang 1 Count'] = language_df.iloc[0]['counts']
        aggregated_data['Topical__Lang 1, %'] = round(language_df.iloc[0]['percentage'], 2) if language_df.iloc[0]['percentage'] != "-" else "-"

        aggregated_data['Topical__Lang 2'] = language_df.iloc[1]['Language']
        aggregated_data['Topical__Lang 2 Count'] = language_df.iloc[1]['counts']
        aggregated_data['Topical__Lang 2, %'] = round(language_df.iloc[1]['percentage'], 2) if language_df.iloc[1]['percentage'] != "-" else "-"

        aggregated_data['Topical__Lang 3'] = language_df.iloc[2]['Language']
        aggregated_data['Topical__Lang 3 Count'] = language_df.iloc[2]['counts']
        aggregated_data['Topical__Lang 3, %'] = round(language_df.iloc[2]['percentage'], 2) if language_df.iloc[2]['percentage'] != "-" else "-"

        df_with_tld = df
        # df_with_tld['tld_domain'] = df_with_tld['Referring page URL'].apply(lambda x: x.split('://')[-1].split('/')[0].replace('www.', '').split('.')[-1])
        df_with_tld['tld'] = df_with_tld['Referring page URL'].apply(lambda x: x.split('://')[-1].split('/')[0].replace('www.', '').split('.')[-1])

        tdl_df = self.count_grouped_by_field(df_with_tld, 'tld')
        aggregated_data['Topical__TLD 1'] = tdl_df.iloc[0]['tld']
        aggregated_data['Topical__TLD 1 Count'] = tdl_df.iloc[0]['counts']
        aggregated_data['Topical__TLD 1, %'] = round(tdl_df.iloc[0]['percentage'], 2) if tdl_df.iloc[0]['percentage'] != "-" else "-"

        aggregated_data['Topical__TLD 2'] = tdl_df.iloc[1]['tld']
        aggregated_data['Topical__TLD 2 Count'] = tdl_df.iloc[1]['counts']
        aggregated_data['Topical__TLD 2, %'] = round(tdl_df.iloc[1]['percentage'], 2) if tdl_df.iloc[1]['percentage'] != "-" else "-"

        aggregated_data['Topical__TLD 3'] = tdl_df.iloc[2]['tld']
        aggregated_data['Topical__TLD 3 Count'] = tdl_df.iloc[2]['counts']
        aggregated_data['Topical__TLD 3, %'] = round(tdl_df.iloc[2]['percentage'], 2) if tdl_df.iloc[2]['percentage'] != "-" else "-"



        # Referring domains/pages with traffic
        aggregated_data["Referring domains/pages with traffic__Domains with traffic"] = df.loc[(df['Domain traffic'] >= 1)].shape[0]
        aggregated_data['Referring domains/pages with traffic__Domains with traffic, %'] = round(aggregated_data['Referring domains/pages with traffic__Domains with traffic'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0
        aggregated_data["Referring domains/pages with traffic__Pages with traffic"] = df.loc[(df['Page traffic'] >= 1)].shape[0]
        aggregated_data['Referring domains/pages with traffic__Pages with traffic, %'] = round(aggregated_data['Referring domains/pages with traffic__Pages with traffic'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0


        # Topical GP Links
        language_gp_df = self.count_grouped_by_field(inner_page_content_with_domain_traffic, "Language")
        aggregated_data['Topical (GP links)__Lang 1'] = language_gp_df.iloc[0]['Language']
        aggregated_data['Topical (GP links)__Lang 1 Count'] = language_gp_df.iloc[0]['counts']
        aggregated_data['Topical (GP links)__Lang 1, %'] = round(language_gp_df.iloc[0]['percentage'], 2) if language_gp_df.iloc[0]['percentage'] != "-" else "-"

        aggregated_data['Topical (GP links)__Lang 2'] = language_gp_df.iloc[1]['Language']
        aggregated_data['Topical (GP links)__Lang 2 Count'] = language_gp_df.iloc[1]['counts']
        aggregated_data['Topical (GP links)__Lang 2, %'] = round(language_gp_df.iloc[1]['percentage'], 2) if language_gp_df.iloc[1]['percentage'] != "-" else "-"

        aggregated_data['Topical (GP links)__Lang 3'] = language_gp_df.iloc[2]['Language']
        aggregated_data['Topical (GP links)__Lang 3 Count'] = language_gp_df.iloc[2]['counts']
        aggregated_data['Topical (GP links)__Lang 3, %'] = round(language_gp_df.iloc[2]['percentage'], 2) if language_gp_df.iloc[2]['percentage'] != "-" else "-"

        df_with_tld_gp = inner_page_content_with_domain_traffic
        # df_with_tld['tld_domain'] = df_with_tld['Referring page URL'].apply(lambda x: x.split('://')[-1].split('/')[0].replace('www.', '').split('.')[-1])
        df_with_tld_gp['tld'] = df_with_tld_gp['Referring page URL'].apply(lambda x: x.split('://')[-1].split('/')[0].replace('www.', '').split('.')[-1])

        tdl_gp_df = self.count_grouped_by_field(df_with_tld_gp, 'tld')
        aggregated_data['Topical (GP links)__TLD 1'] = tdl_gp_df.iloc[0]['tld']
        aggregated_data['Topical (GP links)__TLD 1 Count'] = tdl_gp_df.iloc[0]['counts']
        aggregated_data['Topical (GP links)__TLD 1, %'] = round(tdl_gp_df.iloc[0]['percentage'], 2) if tdl_gp_df.iloc[0]['percentage'] != "-" else "-"

        aggregated_data['Topical (GP links)__TLD 2'] = tdl_gp_df.iloc[1]['tld']
        aggregated_data['Topical (GP links)__TLD 2 Count'] = tdl_gp_df.iloc[1]['counts']
        aggregated_data['Topical (GP links)__TLD 2, %'] = round(tdl_gp_df.iloc[1]['percentage'], 2) if tdl_gp_df.iloc[1]['percentage'] != "-" else "-"

        aggregated_data['Topical (GP links)__TLD 3'] = tdl_gp_df.iloc[2]['tld']
        aggregated_data['Topical (GP links)__TLD 3 Count'] = tdl_gp_df.iloc[2]['counts']
        aggregated_data['Topical (GP links)__TLD 3, %'] = round(tdl_gp_df.iloc[2]['percentage'], 2) if tdl_gp_df.iloc[2]['percentage'] != "-" else "-"

        # Referring pages with keywords
        aggregated_data["Referring pages with keywords__Pages with keywords"] = df.loc[(df['Keywords'] >= 1)].shape[0]
        aggregated_data['Referring pages with keywords__Pages with keywords, %'] = round(aggregated_data['Referring pages with keywords__Pages with keywords'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0

        # Referring pages with backlinks
        aggregated_data["Referring pages with backlinks__Referring pages with backlinks"] = df.loc[(df['Referring domains'] >= 1)].shape[0]
        aggregated_data['Referring pages with backlinks__Referring pages with backlinks, %'] = round(aggregated_data['Referring pages with backlinks__Referring pages with backlinks'] / aggregated_data["Referring domains__Total"], 2) if aggregated_data["Referring domains__Total"] else 0

        quartile_df = dofollow_df.loc[(dofollow_df['Domain rating'] > 20) & (dofollow_df['Domain traffic'] > 1000) & (dofollow_df['Content'] == True)]
        aggregated_data["Referring pages with backlinks__Q1 Traffic Dofollow In Content"] = quartile_df['Domain traffic'].quantile(0.25) if not quartile_df['Domain traffic'].empty else 0
        aggregated_data["Referring pages with backlinks__Q1 DR Dofollow In Content"] = quartile_df['Domain rating'].quantile(0.25) if not quartile_df['Domain rating'].empty else 0
        
        anchor_types, extra_anchor_dfs = self.calculate_anchor_types(_domain, df, branded, exact, partial, generic, True)
        branded_df, exact_df, phrase_df, partial_df, other_df = extra_anchor_dfs
        anchor_types = {f'Anchor type__{key}': value for key, value in anchor_types.items()}
        aggregated_data.update(anchor_types)
        
        inner_page_content_with_domain_traffic_anchor_types = self.calculate_anchor_types(_domain, inner_page_content_with_domain_traffic, branded, exact, partial, generic)
        inner_page_content_with_domain_traffic_anchor_types = {f'Anchor type (content links only)__{key}': value for key, value in inner_page_content_with_domain_traffic_anchor_types.items()}
        aggregated_data.update(inner_page_content_with_domain_traffic_anchor_types)
        
        current_date = datetime.now().replace(day=1)
        for _ in range(1, 13):
            current_date = current_date - timedelta(days=1)
            monthes_ago_df = df.loc[(df['First seen'].dt.month==current_date.month) & (df['First seen'].dt.year==current_date.year)]
            aggregated_data.update(self.backlinks_velocity(monthes_ago_df, spam, submits,  f'Backlinks velocity (Month -{_})'))
            current_date = current_date.replace(day=1)

        return aggregated_data, branded_df, exact_df, phrase_df, partial_df, other_df, spam_df, submits_df
# main = AhrefsFetcher([{'URL':'influencemarketinghub.com', 'Links': ""}], os.getcwd(), 'exact', )
# main.fetch()

# from fetcher.ahrefs import AhrefsFetcher