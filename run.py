from analyzing.analyzer import analyze_files
# from main import generate_tasks
from scrapping.scraper import start_scraper
import os
from pandas import read_csv
import shutil
import pandas as pd

from config import AHREFS_LOGIN
from config import AHREFS_PASS
def prestart():
    os.makedirs(os.path.join(os.getcwd(), 'result'), exist_ok=True)

def get_ahrefs_extra_link():
    verified_link = input("Enter verification code: ")
    return verified_link

# if __name__ == "__main__":
#     links = list(filter(lambda x: x!= "", input("Enter link or list of links separated by ',': ").split(',')))
#     topicals = read_csv('anchors\\topical-words.csv', names=['Topicals'])
#     partial = read_csv('anchors\\partial.csv', names=['Partial'])
#     exact = read_csv('anchors\\exact.csv', names=['Exact'])
#     branded = read_csv('anchors\\branded.csv', usecols = read_csv('anchors\\branded.csv', nrows=1).columns)
#     generic = read_csv('anchors\\generic.csv', names=['Generic'])
#     mode = "subdomains" # exact
#     root_folder = 'downloads'
#     if len(links) > 0:
#         prestart()
#         start_scraper(links, AHREFS_LOGIN, AHREFS_PASS,root_folder, mode, get_ahrefs_extra_link)
#         analyze_files(topicals, partial, exact, branded, generic, root_folder)
#     else:
#         input('Links list cannot be empty')

def generate_tasks(domains, branded, exact, generic, partial, topical):
    # generic_path = generic_entry.get()
    # brand_name_path = brand_name_entry.get()
    # exact_path = exact_entry.get()
    # partial_path = partial_entry.get()
    # topic_path = topic_entry.get()
    # domain_path = domains_entry.get()
    # # try:

    # domains = read_csv(domain_path, names=['Cluster', 'URL', 'Mode', 'Links'],usecols=[0,1,2,3])
    # topicals = read_csv(topic_path, names=['Cluster', 'Topicals'],usecols=[0,1])
    # partial = read_csv(partial_path, names=['Cluster', 'Partial'],usecols=[0,1])
    # exact = read_csv(exact_path, names=['Cluster', 'Exact'],usecols=[0,1])
    # branded = read_csv(brand_name_path, names=['Cluster', 'Branded'],usecols=[0,1])
    # generic = read_csv(generic_path, names=['Cluster', 'Generic'],usecols=[0,1])
    tasks = []

    

    for index, _domain in domains.iterrows():
        key_exists = any(_domain["Cluster"] == task.get("Cluster") and _domain["Mode"] == task.get("Mode")  for task in tasks)


        domain = _domain.to_dict()
        task = {}
        if not key_exists:
            task['Cluster'] = domain.pop('Cluster')
            task['Mode'] = domain.pop('Mode')
            task['Domains'] = [domain]
            tasks.append(task)
        else:
            current_task = next((item for item in tasks if _domain["Cluster"] in item.values() and _domain["Mode"] in item.values()), None)
            # print(str(_domain['Links']))
            # print(type(_domain['Links']))
            if str(_domain['Links']) != "nan":
                task['Cluster'] = domain.pop('Cluster')
                task['Domains'] = [domain]
                tasks.append(task) 
            else:
                del domain['Cluster']
                del domain['Mode']
                current_task['Domains'].append(domain)

    all_branded_dict = branded.groupby('Cluster')['Branded'].agg(list).to_dict()
    all_exact_dict = exact.groupby('Cluster')['Exact'].agg(list).to_dict()
    all_generic_dict = generic.groupby('Cluster')['Generic'].agg(list).to_dict()
    all_partial_dict = partial.groupby('Cluster')['Partial'].agg(list).to_dict()
    all_topical_dict = topical.groupby('Cluster')['Topicals'].agg(list).to_dict()

    for task in tasks:
        if task['Cluster'] in all_branded_dict:
            task['Branded'] = all_branded_dict[task['Cluster']]

    for task in tasks:
        if task['Cluster'] in all_exact_dict:
            task['Exact'] = all_exact_dict[task['Cluster']]

    for task in tasks:
        if task['Cluster'] in all_generic_dict:
            task['Generic'] = all_generic_dict[task['Cluster']]

    for task in tasks:
        if task['Cluster'] in all_partial_dict:
            task['Partial'] = all_partial_dict[task['Cluster']]

    for task in tasks:
        if task['Cluster'] in all_topical_dict:
            task['Topicals'] = all_topical_dict[task['Cluster']]

    print(tasks)

def join_files_by_parent_link(root_folder, child_link, parent_link):
    base_path = os.path.join(os.getcwd(),'downloads', 'cluster 1')
    _child_link = child_link.replace('http://', '').replace('https://', '').replace('/','_')
    _parent_link = parent_link.replace('http://', '').replace('https://', '').replace('/','_')
    if os.path.exists(os.path.join(base_path, _parent_link)):
        child_dirs = [_dir for _dir in os.listdir(os.path.join(base_path, _child_link)) 
         if os.path.isdir(os.path.join(base_path, _child_link, _dir))]
        for _child_dir in child_dirs:
            child_files = [_file for _file in os.listdir(os.path.join(base_path, _child_link, _child_dir)) 
                if os.path.isdir(os.path.join(base_path, _child_link,_child_dir))]
            for child_file in child_files:
                child_file_path = os.path.join(base_path, _child_link,_child_dir, child_file)
                parent_dir_path = os.path.join(base_path, _parent_link, _child_dir)
                if _child_dir == 'result':
                    result_parent_file = [s for s in os.listdir(parent_dir_path) if '.xlsx' in s][0]
                    result_parent_file_path = os.path.join(parent_dir_path, result_parent_file)
                    df_parent = pd.read_excel(io=result_parent_file_path, index_col=[0])
                    df_child = pd.read_excel(io=child_file_path, index_col=[0])
                    new_df = pd.concat([df_parent, df_child], ignore_index=True)
                    all_data = new_df.drop_duplicates(subset='Referring page URL', keep="last")
                    result_parent_file_path = os.path.join(parent_dir_path, str(result_parent_file).replace('.xlsx','_1.xlsx'))
                    all_data.to_excel(result_parent_file_path, index=True)
                else:
                    shutil.copy(child_file_path, parent_dir_path)
        # shutil.rmtree(os.path.join(base_path, _child_link), ignore_errors=True)
        print(child_dirs)


if __name__ == "__main__":
    # domains = read_csv('free-slots-1/domains.csv', names=['Cluster', 'URL', 'Mode', 'Links'], sep=";",usecols=[0,1,2,3])
    # print(domains)
    # topical = read_csv('free-slots-1/topical-words.csv', names=['Cluster', 'Topicals'], sep=";",usecols=[0,1])
    # partial = read_csv('free-slots-1/partial.csv', names=['Cluster','Partial'], sep=";",usecols=[0,1])
    # generic = read_csv('free-slots-1/generic.csv', names=['Cluster', 'Generic'], sep=";",usecols=[0,1])
    # exact = read_csv('free-slots-1/exact.csv', names=['Cluster','Exact'], sep=";",usecols=[0,1])
    # branded = read_csv('free-slots-1/branded.csv', names=['Cluster', 'Branded'], sep=";",usecols=[0,1])
    # generate_tasks(domains, branded, exact, generic, partial, topical)
    # root_folder = os.path.join(os.getcwd(),'downloads', 'cluster 1')
    # join_files_by_parent_link(root_folder=root_folder, 
    #                           child_link="casino.betfair.com_promotions", 
    #                           parent_link="bookiesbonuses.com_casino-bonus")
    # if len(links) > 0:
    #     prestart()
    #     start_scraper(links, AHREFS_LOGIN, AHREFS_PASS,root_folder, mode, get_ahrefs_extra_link)
    #     analyze_files(topicals, partial, exact, branded, generic, root_folder)
    # else:
    #     input('Links list cannot be empty')
    from fetcher.ahrefs import AhrefsFetcher
    ahrefs = AhrefsFetcher(
    first_layer_links='',
    root_folder='',
    mode='',
    topicals='',
    branded='',
    exact='',
    partial='',
    generic='',
    spam='',
    cluster='',
    submits='',
    cookies_file='fetcher/cookies.json',
        )
    t = ahrefs.make_request('youtube.com', 'exact', 'backlink')
    t.to_csv('youtube.csv')

