import pandas as pd
import numpy as np
import os
import asyncio
import re
from datetime import datetime, timedelta
from xlsxwriter.worksheet import Worksheet
from analyzing.DataForSeo import DataForSeo, make_requests

pd.options.mode.chained_assignment = None  # default='warn'

def analyze_files(domains: list[str], topicals, partial, exact, branded, generic, root_folder,cluster, spam, submits, seo_login, seo_pass, error_links: list = [], doenst_make_request_to_dataseo=False):
    
    files = get_files_from_directory(root_folder)
    calculated_data = []
    checked_domains = []
    branded_dfs, exact_dfs, phrase_dfs, partial_dfs, other_dfs, spam_dfs, submits_dfs  = [], [], [], [], [], [], []
    for file in files:
        file_name = get_file_name(file)
        df = create_df_from_file(file)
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
        
        aggregated_data, branded_df, exact_df, phrase_df, partial_df, other_df, spam_df, submits_df = calculate_data(df, __domain, file_name, topicals, branded, exact, partial, generic, spam, submits, seo_login, seo_pass, doenst_make_request_to_dataseo)
        branded_dfs.append(branded_df)
        exact_dfs.append(exact_df)
        phrase_dfs.append(phrase_df)
        partial_dfs.append(partial_df)
        other_dfs.append(other_df)
        spam_dfs.append(spam_df)
        submits_dfs.append(submits_df)
        calculated_data.append(aggregated_data)

    df = pd.DataFrame(calculated_data)
    zero_domains = list(set(domains) - set(checked_domains))
    empty_df = pd.DataFrame(zero_domains, columns=['__URL'])
    if len(error_links) > 0:
        columns = df.columns
        error_links_df = pd.DataFrame(columns=columns)
        error_links_df['__URL'] = error_links
        error_links_df = error_links_df.fillna("-")

        df = pd.concat([df, empty_df, error_links_df])
        df = df.fillna(0)
    
    writer = pd.ExcelWriter(f'{root_folder}/{cluster}.xlsx', engine='xlsxwriter')
    df.to_excel(writer, sheet_name='Metrics', startrow=1, index=False)
    
    workbook  = writer.book
    worksheet: Worksheet = writer.sheets['Metrics']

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
        worksheet.write(0, index-8, header_name)

    pd.concat(branded_dfs).drop_duplicates(subset='Anchor')['Anchor'].to_excel(writer, sheet_name='Branded', startrow=0, index=False) 
    pd.concat(exact_dfs).drop_duplicates(subset='Anchor')['Anchor'].to_excel(writer, sheet_name='Exact', startrow=0, index=False)
    pd.concat(phrase_dfs).drop_duplicates(subset='Anchor')['Anchor'].to_excel(writer, sheet_name='Phrase', startrow=0, index=False) 
    pd.concat(partial_dfs).drop_duplicates(subset='Anchor')['Anchor'].to_excel(writer, sheet_name='Partial', startrow=0, index=False)
    pd.concat(other_dfs).drop_duplicates(subset='Anchor')['Anchor'].to_excel(writer, sheet_name='Other', startrow=0, index=False) 
    pd.concat(spam_dfs).drop_duplicates(subset=["Referring page URL", 'Anchor'])[["Referring page URL", 'Anchor']].to_excel(writer, sheet_name='Spam', startrow=0, index=False) 
    pd.concat(submits_dfs).drop_duplicates(subset=["Referring page URL", 'Anchor'])[["Referring page URL", 'Anchor']].to_excel(writer, sheet_name='Submit', startrow=0, index=False) 
    
    writer.close()

def get_file_name(file: str):
    return file.split('/')[-1].replace('.xlsx', '')


def get_files_from_directory(root_folder: str ='downloads'):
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

def create_df_from_file(file):
    df = pd.read_excel(file, 'Sheet1')
    if df.empty:
        return df 
    df['First seen'] = pd.to_datetime(df['First seen'])
    df = df.replace(np.nan,'',regex=True)
    return df


def _remove_rows(main_df: pd.DataFrame, additional_df: pd.DataFrame) -> pd.DataFrame:
    merged = main_df.merge(additional_df, on=main_df.columns.tolist(), how='left', indicator=True)
    result_df = merged[merged['_merge'] == 'left_only']
    result_df = result_df.drop(columns=['_merge'])
    return result_df

def backlinks_velocity(df: pd.DataFrame, prefix: str='') -> dict:
    '''
    Homepage	
    Inner-page content
    Inner-page content with domain traffic 1000+ visitors/month, %
    Message board
    Other
    Total 
    '''
    homepage = df[df['Referring page URL'].str.count(r'^((?:https?:\/\/)?(?:[^@\n]+@)?(?:www\.)?[^:\/\n?]+\/?)$')>0]
    inner_page_content = df.loc[(df['Nofollow']== False) & (df['UGC'] == False) & (df["Sponsored"] == False) & (df["Type"] == "text") & (df["Content"] == True)]
    inner_page_content_with_domain_traffic = df.loc[(df['Nofollow']== False) & (df['UGC'] == False) & (df["Sponsored"] == False) & (df["Type"] == "text") & (df["Content"] == True) & (df["Domain rating"] > 10) & (df["Domain traffic"] > 1000)]
    message_board = df.loc[df['Platform'] == 'message-boards']

    data = {}
    data["Total"] = df.shape[0]
    data['Homepage'] = homepage.shape[0]
    data["Inner-page content"] = inner_page_content.shape[0]
    data["Inner-page content with domain traffic 1000+ visitors/month"] = inner_page_content_with_domain_traffic.shape[0]
    data["Message board"] = message_board.shape[0]
    # data['Inner-page content with domain traffic 1000+ visitors/month, %'] = data['Inner-page content with domain traffic 1000+ visitors/month'] / data["Total"] if data["Total"] else 0
    
    df_without_homepages = _remove_rows(df, homepage)
    df_without_homepages_and_inner_page_content = _remove_rows(df_without_homepages, inner_page_content)
    df_without_homepages_and_inner_page_content_and_inner_page_content_with_domain_traffic = _remove_rows(df_without_homepages_and_inner_page_content, inner_page_content_with_domain_traffic)
    df_without_homepages_and_inner_page_content_and_inner_page_content_with_domain_traffic_and_message_board = _remove_rows(df_without_homepages_and_inner_page_content_and_inner_page_content_with_domain_traffic, message_board)
    
    data['Other'] = df_without_homepages_and_inner_page_content_and_inner_page_content_with_domain_traffic_and_message_board.shape[0]
    # data['Other, %'] = data['Other'] / data["Total"]  if data["Total"] else 0
    
    data = {f"{prefix}__{key}": value for key, value in data.items()}
    return data

def calculate_anchor_types(_domain: str, df: pd.DataFrame, branded: pd.DataFrame, exact: pd.DataFrame, partial: pd.DataFrame, generic: pd.DataFrame, return_anchor_dfs: bool=False) -> dict: 
    '''
    Branded	
    Branded, %
    Branded exact
    Branded exact, %
    Branded partial	
    Branded partial, %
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
    brandeds = branded['Branded'].tolist()
    brandeds_df = df[df['Anchor'].isin(brandeds)]
    data['Branded'] = brandeds_df.shape[0]
    data['Branded, %'] =  data['Branded'] / df.shape[0] if df.shape[0] else 0

    df_without_brandeds = _remove_rows(df, brandeds_df)

    brandeds_with_exact = []
    for _branded in brandeds:
        for _exact in exact['Exact'].tolist():
            brandeds_with_exact.append(f"{_branded} {_exact}")

    brandeds_with_exacts_df = df_without_brandeds[df_without_brandeds['Anchor'].isin(brandeds_with_exact)]
    data['Branded exact'] = brandeds_with_exacts_df.shape[0]
    data['Branded exact, %'] =  data['Branded exact'] / df.shape[0]  if df.shape[0] else 0

    df_without_brandeds_and_exact = _remove_rows(df_without_brandeds, brandeds_with_exacts_df)

    brandeds_with_partial = []
    for _branded in brandeds:
        for _partial in partial['Partial'].tolist():
            brandeds_with_partial.append(f"{_branded} {_partial}")

    brandeds_with_partial_df = df_without_brandeds_and_exact[df_without_brandeds_and_exact['Anchor'].isin(brandeds_with_partial)]

    data['Branded partial'] = brandeds_with_partial_df.shape[0]
    data['Branded partial, %'] =  data['Branded partial'] / df.shape[0]  if df.shape[0] else 0
    
    nacked_df: df = df[df['Anchor'].str.contains('|'.join(['http']), case=False, regex=True)==True]
    data['Naked'] = nacked_df.shape[0]
    data['Naked, %'] =  data['Naked'] / df.shape[0]  if df.shape[0] else 0

    generic_re = '|'.join(generic['Generic'].tolist()).replace('^', '\^').replace('$', '\$').replace('.', '\.').replace('?', '\?').replace('*', '\*').replace('+', '\+')
    generic_df: df = df[df['Anchor'].str.contains(generic_re, case=False, regex=True)==True]
    data['Generic'] = generic_df.shape[0]
    data['Generic, %'] =  data['Generic'] / df.shape[0]  if df.shape[0] else 0


    df_without_brandeds_partial_and_exact = _remove_rows(df_without_brandeds_and_exact, brandeds_with_partial_df)

    df_without_brandeds_partial_and_only_exact = df_without_brandeds_partial_and_exact[df_without_brandeds_partial_and_exact['Anchor'].isin(exact['Exact'].tolist())]
    data['Exact'] = df_without_brandeds_partial_and_only_exact.shape[0]
    data['Exact, %'] =  data['Exact'] / df.shape[0]  if df.shape[0] else 0

    df_without_brandeds_partial_and_exact_and_only_exact = _remove_rows(df_without_brandeds_partial_and_exact, df_without_brandeds_partial_and_only_exact)
    exect_re = '|'.join(exact['Exact'].tolist()).replace('^', '\^').replace('$', '\$').replace('.', '\.').replace('?', '\?').replace('*', '\*').replace('+', '\+')
    phrase_df = df_without_brandeds_partial_and_exact_and_only_exact[df_without_brandeds_partial_and_exact_and_only_exact['Anchor'].str.contains(exect_re, case=False, regex=True)==True]
    data['Phrase'] = phrase_df.shape[0]
    data['Phrase, %'] =  data['Phrase'] / df.shape[0]  if df.shape[0] else 0

    df_without_brandeds_partial_and_exact_partial_and_only_exact = _remove_rows(df_without_brandeds_partial_and_exact_and_only_exact, phrase_df)
    partial_df = df_without_brandeds_partial_and_exact_partial_and_only_exact[df_without_brandeds_partial_and_exact_partial_and_only_exact['Anchor'].isin(partial['Partial'].tolist())]
    data['Partial'] = partial_df.shape[0]
    data['Partial, %'] =  data['Partial'] / df.shape[0] if df.shape[0] else 0

    empty_df = df.loc[df['Anchor'] == '']
    data['Empty'] = empty_df.shape[0]
    data['Empty, %'] =  data['Empty'] / df.shape[0]  if df.shape[0] else 0
    
    other_df = _remove_rows(_remove_rows(_remove_rows(_remove_rows(df_without_brandeds_partial_and_exact_partial_and_only_exact, partial_df), nacked_df), generic_df), empty_df)
    
    data['Other'] = other_df.shape[0]
    # data['Other'] = df.shape[0] - data['Empty'] - data['Naked'] - data['Generic'] - data['Phrase'] - data['Partial'] - data['Exact'] - data['Branded partial'] - data['Branded exact'] - data['Branded']
    data['Other, %'] =  data['Other'] / df.shape[0] if df.shape[0] else 0
    if return_anchor_dfs:
        all_branded_df = pd.concat([brandeds_df, brandeds_with_partial_df, brandeds_with_partial_df])
        return data, (all_branded_df, df_without_brandeds_partial_and_only_exact, phrase_df, partial_df, other_df)
    return data

def get_indexed_df(df: pd.DataFrame, login: str, password: str, doenst_make_request_to_dataseo) -> pd.DataFrame:
    if doenst_make_request_to_dataseo:
        return pd.DataFrame([], columns=["Referring page URL", "is_indexed"])
    list_urls = df['Referring page URL'].to_list()
    
    responses = asyncio.run(make_requests(login, password, list_urls))
    rows = []
    for res in responses:
        url = res.get('tasks', [{}])[0].get('data', {}).get('keyword', '')
        result = res.get('tasks', [{}])[0].get('result', [{}])
        is_indexed = any(r.get('keyword') == url for r in result)

        row = {"Referring page URL": url, "is_indexed":is_indexed}
        rows.append(row)
    
    return pd.DataFrame(rows, columns=["Referring page URL", "is_indexed"])

def count_indexed_urls(df: pd.DataFrame, df_with_indexes: pd.DataFrame) -> int:
    merged_df = pd.merge(df, df_with_indexes, on='Referring page URL', how='inner')

    indexed_df = merged_df[merged_df['is_indexed'] == 1]

    count_indexed = indexed_df.shape[0]
    return count_indexed
        

    
    


def count_grouped_by_field(df: pd.DataFrame, field: str) -> pd.DataFrame:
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


def calculate_data(df: pd.DataFrame, _domain:str,  file_name: str, topicals: pd.DataFrame, branded: pd.DataFrame, exact: pd.DataFrame, partial: pd.DataFrame, generic: pd.DataFrame, spam: pd.DataFrame, submits: pd.DataFrame, seo_login: str, seo_pass: str, doenst_make_request_to_dataseo) -> dict:
    
    aggregated_data = {}

    df_with_indexes = get_indexed_df(df, seo_login, seo_pass, doenst_make_request_to_dataseo)

    # Reffering Domains
    aggregated_data["__URL"] = _domain
    aggregated_data["Referring domains__Total"] = df.shape[0]
    aggregated_data["Referring domains__Total Indexed"] = count_indexed_urls(df, df_with_indexes)

    dofollow_df = df.loc[(df['Nofollow']== False) & (df['UGC'] == False) & (df["Sponsored"] == False)]
    aggregated_data["Referring domains__Dofollow"] = dofollow_df.shape[0]
    aggregated_data['Referring domains__Dofollow, %'] = aggregated_data["Referring domains__Dofollow"] / aggregated_data['Referring domains__Total'] if aggregated_data['Referring domains__Total'] else 0
    aggregated_data["Referring domains__Dofollow Indexed"] = count_indexed_urls(dofollow_df, df_with_indexes)

    # Backlink Type
    # df without spam rows

    spam_df = df[df['Referring page URL'].apply(lambda url: any(spam_el in url for spam_el in spam))]
    aggregated_data['Backlink type__Spam'] = spam_df.shape[0]
    aggregated_data['Backlink type__Spam, %'] = aggregated_data['Backlink type__Spam'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0
    aggregated_data["Backlink type__Spam Indexed"] = count_indexed_urls(spam_df, df_with_indexes)


    df = _remove_rows(df, spam_df)

    # df without spam and submits rows

    submits_df = df[df['Referring page URL'].apply(lambda url: any(submits_el in url for submits_el in submits))]
    aggregated_data['Backlink type__Submits'] = submits_df.shape[0]
    aggregated_data['Backlink type__Submits, %'] = aggregated_data['Backlink type__Submits'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0
    aggregated_data["Backlink type__Submits Indexed"] = count_indexed_urls(submits_df, df_with_indexes)

    df = _remove_rows(df, submits_df)
    
    # 1 
    homepage = df[df['Referring page URL'].str.count(r'^((?:https?:\/\/)?(?:[^@\n]+@)?(?:www\.)?[^:\/\n?]+\/?)$')>0]
    aggregated_data['Backlink type__Homepage'] = homepage.shape[0]
    aggregated_data['Backlink type__Homepage, %'] = aggregated_data['Backlink type__Homepage'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0
    aggregated_data["Backlink type__Homepage Indexed"] = count_indexed_urls(homepage, df_with_indexes)

    df_without_homepages = _remove_rows(df, homepage)

    # 2
    message_board = df_without_homepages.loc[df_without_homepages['Platform'] == 'message-boards']
    aggregated_data["Backlink type__Message board"] = message_board.shape[0]
    aggregated_data["Backlink type__Message board, %"] = aggregated_data['Backlink type__Message board'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0
    aggregated_data["Backlink type__Message board Indexed"] = count_indexed_urls(message_board, df_with_indexes)

    df_without_homepages_and_message_board = _remove_rows(df_without_homepages, message_board)

    # 3
    inner_page_content = df_without_homepages_and_message_board.loc[(df_without_homepages_and_message_board['Nofollow']== False) & (df_without_homepages_and_message_board['UGC'] == False) & (df_without_homepages_and_message_board["Sponsored"] == False) & (df_without_homepages_and_message_board["Type"] == "text") & (df_without_homepages_and_message_board["Content"] == True)]
    inner_page_content_with_domain_traffic = df_without_homepages_and_message_board.loc[(df_without_homepages_and_message_board['Nofollow']== False) & (df_without_homepages_and_message_board['UGC'] == False) & (df_without_homepages_and_message_board["Sponsored"] == False) & (df_without_homepages_and_message_board["Type"] == "text") & (df_without_homepages_and_message_board["Content"] == True) & (df_without_homepages_and_message_board["Domain rating"] > 10) & (df_without_homepages_and_message_board["Domain traffic"] > 1000)]
    aggregated_data["Backlink type__Inner-page content"] = inner_page_content.shape[0]
    aggregated_data['Backlink type__Inner-page content, %'] = aggregated_data['Backlink type__Inner-page content'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0
    aggregated_data["Backlink type__Inner-page content Indexed"] = count_indexed_urls(inner_page_content, df_with_indexes)
    
    aggregated_data["Backlink type__Inner-page content with domain traffic 1000+ visitors/month"] = inner_page_content_with_domain_traffic.shape[0]
    aggregated_data['Backlink type__Inner-page content with domain traffic 1000+ visitors/month, %'] = aggregated_data['Backlink type__Inner-page content with domain traffic 1000+ visitors/month'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0
    aggregated_data["Backlink type__Inner-page content with domain traffic 1000+ visitors/month Indexed"] = count_indexed_urls(inner_page_content_with_domain_traffic, df_with_indexes)

    df_without_homepages_and_message_board_and_inner_page_content = _remove_rows(df_without_homepages_and_message_board, inner_page_content)

    aggregated_data['Backlink type__Other'] = df_without_homepages_and_message_board_and_inner_page_content.shape[0]
    aggregated_data['Backlink type__Other, %'] = aggregated_data['Backlink type__Other'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0
    aggregated_data["Backlink type__Other Indexed"] = count_indexed_urls(df_without_homepages_and_message_board_and_inner_page_content, df_with_indexes)
    
    # Topic

    re_topicals = '|'.join(topicals['Topicals'].tolist()).replace('^', '\^').replace('$', '\$').replace('.', '\.').replace('?', '\?').replace('*', '\*').replace('+', '\+')
    topical: df = df[df['Referring page title'].str.contains(re_topicals, case=False, regex=True)==True] 
    aggregated_data['Topical__Topical'] = topical.shape[0]
    aggregated_data['Topical__Topical, %'] = aggregated_data['Topical__Topical'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0
    
    en = df[df['Language'].str.contains('en')]
    aggregated_data['Topical__EN'] = en.shape[0]
    aggregated_data['Topical__EN, %'] = aggregated_data['Topical__EN'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0

    language_df = count_grouped_by_field(df, "Language")
    aggregated_data['Topical__Lang 1'] = language_df.iloc[0]['Language']
    aggregated_data['Topical__Lang 1 Count'] = language_df.iloc[0]['counts']
    aggregated_data['Topical__Lang 1, %'] = language_df.iloc[0]['percentage']

    aggregated_data['Topical__Lang 2'] = language_df.iloc[1]['Language']
    aggregated_data['Topical__Lang 2 Count'] = language_df.iloc[1]['counts']
    aggregated_data['Topical__Lang 2, %'] = language_df.iloc[1]['percentage']

    aggregated_data['Topical__Lang 3'] = language_df.iloc[2]['Language']
    aggregated_data['Topical__Lang 3 Count'] = language_df.iloc[2]['counts']
    aggregated_data['Topical__Lang 3, %'] = language_df.iloc[2]['percentage']

    df_with_tld = df
    # df_with_tld['tld_domain'] = df_with_tld['Referring page URL'].apply(lambda x: x.split('://')[-1].split('/')[0].replace('www.', '').split('.')[-1])
    df_with_tld['tld'] = df_with_tld['Referring page URL'].apply(lambda x: x.split('://')[-1].split('/')[0].replace('www.', '').split('.')[-1])

    tdl_df = count_grouped_by_field(df_with_tld, 'tld')
    aggregated_data['Topical__TLD 1'] = tdl_df.iloc[0]['tld']
    aggregated_data['Topical__TLD 1 Count'] = tdl_df.iloc[0]['counts']
    aggregated_data['Topical__TLD 1, %'] = tdl_df.iloc[0]['percentage']

    aggregated_data['Topical__TLD 2'] = tdl_df.iloc[1]['tld']
    aggregated_data['Topical__TLD 2 Count'] = tdl_df.iloc[1]['counts']
    aggregated_data['Topical__TLD 2, %'] = tdl_df.iloc[1]['percentage']

    aggregated_data['Topical__TLD 3'] = tdl_df.iloc[2]['tld']
    aggregated_data['Topical__TLD 3 Count'] = tdl_df.iloc[2]['counts']
    aggregated_data['Topical__TLD 3, %'] = tdl_df.iloc[2]['percentage']



    # Referring domains/pages with traffic
    aggregated_data["Referring domains/pages with traffic__Domains with traffic"] = df.loc[(df['Domain traffic'] >= 1)].shape[0]
    aggregated_data['Referring domains/pages with traffic__Domains with traffic, %'] = aggregated_data['Referring domains/pages with traffic__Domains with traffic'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0
    aggregated_data["Referring domains/pages with traffic__Pages with traffic"] = df.loc[(df['Page traffic'] >= 1)].shape[0]
    aggregated_data['Referring domains/pages with traffic__Pages with traffic, %'] = aggregated_data['Referring domains/pages with traffic__Pages with traffic'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0


    # Topical GP Links
    language_gp_df = count_grouped_by_field(inner_page_content_with_domain_traffic, "Language")
    aggregated_data['Topical (GP links)__Lang 1'] = language_gp_df.iloc[0]['Language']
    aggregated_data['Topical (GP links)__Lang 1 Count'] = language_gp_df.iloc[0]['counts']
    aggregated_data['Topical (GP links)__Lang 1, %'] = language_gp_df.iloc[0]['percentage']

    aggregated_data['Topical (GP links)__Lang 2'] = language_gp_df.iloc[1]['Language']
    aggregated_data['Topical (GP links)__Lang 2 Count'] = language_gp_df.iloc[1]['counts']
    aggregated_data['Topical (GP links)__Lang 2, %'] = language_gp_df.iloc[1]['percentage']

    aggregated_data['Topical (GP links)__Lang 3'] = language_gp_df.iloc[2]['Language']
    aggregated_data['Topical (GP links)__Lang 3 Count'] = language_gp_df.iloc[2]['counts']
    aggregated_data['Topical (GP links)__Lang 3, %'] = language_gp_df.iloc[2]['percentage']

    df_with_tld_gp = inner_page_content_with_domain_traffic
    # df_with_tld['tld_domain'] = df_with_tld['Referring page URL'].apply(lambda x: x.split('://')[-1].split('/')[0].replace('www.', '').split('.')[-1])
    df_with_tld_gp['tld'] = df_with_tld_gp['Referring page URL'].apply(lambda x: x.split('://')[-1].split('/')[0].replace('www.', '').split('.')[-1])

    tdl_gp_df = count_grouped_by_field(df_with_tld_gp, 'tld')
    aggregated_data['Topical (GP links)__TLD 1'] = tdl_gp_df.iloc[0]['tld']
    aggregated_data['Topical (GP links)__TLD 1 Count'] = tdl_gp_df.iloc[0]['counts']
    aggregated_data['Topical (GP links)__TLD 1, %'] = tdl_gp_df.iloc[0]['percentage']

    aggregated_data['Topical (GP links)__TLD 2'] = tdl_gp_df.iloc[1]['tld']
    aggregated_data['Topical (GP links)__TLD 2 Count'] = tdl_gp_df.iloc[1]['counts']
    aggregated_data['Topical (GP links)__TLD 2, %'] = tdl_gp_df.iloc[1]['percentage']

    aggregated_data['Topical (GP links)__TLD 3'] = tdl_gp_df.iloc[2]['tld']
    aggregated_data['Topical (GP links)__TLD 3 Count'] = tdl_gp_df.iloc[2]['counts']
    aggregated_data['Topical (GP links)__TLD 3, %'] = tdl_gp_df.iloc[2]['percentage']

    # Referring pages with keywords
    aggregated_data["Referring pages with keywords__Pages with keywords"] = df.loc[(df['Keywords'] >= 1)].shape[0]
    aggregated_data['Referring pages with keywords__Pages with keywords, %'] = aggregated_data['Referring pages with keywords__Pages with keywords'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0

    # Referring pages with backlinks
    aggregated_data["Referring pages with backlinks__Referring pages with backlinks"] = df.loc[(df['Referring domains'] >= 1)].shape[0]
    aggregated_data['Referring pages with backlinks__Referring pages with backlinks, %'] = aggregated_data['Referring pages with backlinks__Referring pages with backlinks'] / aggregated_data["Referring domains__Total"] if aggregated_data["Referring domains__Total"] else 0
    
    anchor_types, extra_anchor_dfs = calculate_anchor_types(_domain, df, branded, exact, partial, generic, True)
    branded_df, exact_df, phrase_df, partial_df, other_df = extra_anchor_dfs
    anchor_types = {f'Anchor type__{key}': value for key, value in anchor_types.items()}
    aggregated_data.update(anchor_types)
    
    inner_page_content_with_domain_traffic_anchor_types = calculate_anchor_types(_domain, inner_page_content_with_domain_traffic, branded, exact, partial, generic)
    inner_page_content_with_domain_traffic_anchor_types = {f'Anchor type (content links only)__{key}': value for key, value in inner_page_content_with_domain_traffic_anchor_types.items()}
    aggregated_data.update(inner_page_content_with_domain_traffic_anchor_types)
    
    current_date = datetime.now().replace(day=1)
    for _ in range(1, 13):
        current_date = current_date - timedelta(days=1)
        monthes_ago_df = df.loc[(df['First seen'].dt.month==current_date.month) & (df['First seen'].dt.year==current_date.year)]
        aggregated_data.update(backlinks_velocity(monthes_ago_df, f'Backlinks velocity (Month -{_})'))
        current_date = current_date.replace(day=1)

    return aggregated_data, branded_df, exact_df, phrase_df, partial_df, other_df, spam_df, submits_df
