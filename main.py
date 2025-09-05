import json
import os
import tkinter as tk
from tkinter import ttk
from tkinter import Scrollbar, filedialog
from pandas import read_csv
import pandas as pd
from tkinter import font
# from analyzing.DataForSeo import DataForSeo
from analyzing.analyzer import analyze_files
from fetcher.header_generator import CustomHeaderGenerator
from scrapping.scraper import start_scraper, get_driver
from scrapping.utils.driver import get_options
from fetcher.ahrefs_plus_dataforseo import AhrefsPlusDataForSeo
from fetcher.ahrefs import AhrefsFetcher, InvalidCookiesException
from fetcher.DataForSeo import DataForSeo



def prestart(folder_name: str ):
    os.makedirs(os.path.join(os.getcwd(), folder_name), exist_ok=True)

def get_ahrefs_extra_link():
    link = []
    def get_link():
        link.append(link_entry.get())
        popup.destroy()

    popup = tk.Toplevel(root)
    popup.title("Need ahrefs link")
    link_label = tk.Label(popup, text="Enter Link:")
    link_label.pack()
    link_entry = tk.Entry(popup)
    link_entry.pack()
    continue_button = tk.Button(popup, text="Continue", command=get_link)
    continue_button.pack()

    root.wait_window(popup)
    return link[0]

def show_popup(text: str):
    popup = tk.Toplevel(root)
    popup.title("Info")
    link_label = tk.Label(popup, text=text)
    link_label.pack()
    continue_button = tk.Button(popup, text="Continue", command=popup.destroy)
    continue_button.pack()

def browse_generic_file():
    file_path = filedialog.askopenfilename()
    generic_entry.delete(0, tk.END)
    generic_entry.insert(0, file_path)

def browse_cookies_file():
    file_path = filedialog.askopenfilename()
    cookies_entry.delete(0, tk.END)
    cookies_entry.insert(0, file_path)

def browse_partial_file():
    file_path = filedialog.askopenfilename()
    partial_entry.delete(0, tk.END)
    partial_entry.insert(0, file_path)

def browse_submits_file():
    file_path = filedialog.askopenfilename()
    submits_entry.delete(0, tk.END)
    submits_entry.insert(0, file_path)

def browse_spam_file():
    file_path = filedialog.askopenfilename()
    spam_entry.delete(0, tk.END)
    spam_entry.insert(0, file_path)

def browse_exact_file():
    file_path = filedialog.askopenfilename()
    exact_entry.delete(0, tk.END)
    exact_entry.insert(0, file_path)

def browse_brand_name_file():
    file_path = filedialog.askopenfilename()
    brand_name_entry.delete(0, tk.END)
    brand_name_entry.insert(0, file_path)

def browse_topic_file():
    file_path = filedialog.askopenfilename()
    topic_entry.delete(0, tk.END)
    topic_entry.insert(0, file_path)

def browse_domain_file():
    file_path = filedialog.askopenfilename()
    domains_entry.delete(0, tk.END)
    domains_entry.insert(0, file_path)

def browse_root_folder_path():
    file_path = filedialog.askdirectory()
    root_folder_entry.delete(0, tk.END)
    root_folder_entry.insert(0, file_path)

def browse_check_indexing_only_file():
    file_path = filedialog.askopenfilename()
    check_indexing_only_entry.delete(0, tk.END)
    check_indexing_only_entry.insert(0, file_path)


root = tk.Tk()
root.title("Scrapping ahrefs")
root.geometry("600x800")

columns = 3
content = root

bold_text = font.Font(family="Helvetica", size=12, weight="bold")

# Column 1
ahrefs_label = tk.Label(content, text="Ahrefs", font=bold_text)
ahrefs_label.grid(column=1, row=1)


cookies_label = tk.Label(content, text="Cookies File:")
cookies_label.grid(column=1, row=2)

cookies_entry = tk.Entry(content)
cookies_entry.grid(column=1, row=3)

browse_cookies_entry = tk.Button(content, text="Browse", command=browse_cookies_file)
browse_cookies_entry.grid(column=1, row=4)

user_agent_label = tk.Label(content, text="User-Agent:")
user_agent_label.grid(column=1, row=5)
user_agent_entry = tk.Entry(content)
user_agent_entry.grid(column=1, row=6)

# sec_ch_ua_label = tk.Label(content, text="Sec-Ch-Ua:")
# sec_ch_ua_label.grid(column=1, row=7)
# sec_ch_ua_entry = tk.Entry(content)
# sec_ch_ua_entry.grid(column=1, row=8)

dataforseo_label = tk.Label(content, text="DataForSeo", font=bold_text)
dataforseo_label.grid(column=1, row=9)


seo_login_label = tk.Label(content, text="DataForSeo Login:")
seo_login_label.grid(column=1, row=10)

seo_login_entry = tk.Entry(content)
seo_login_entry.grid(column=1, row=11)


seo_pass_label = tk.Label(content, text="DataForSeo Password:")
seo_pass_label.grid(column=1, row=12)

seo_pass_entry = tk.Entry(content, show='*')
seo_pass_entry.grid(column=1, row=13)

root_folder_label = tk.Label(content, text="Root folder name:")
root_folder_label.grid(column=1, row=14)

root_folder_entry = tk.Entry(content)
root_folder_entry.grid(column=1, row=15)

# Column 2
generic_label = tk.Label(content, text="Generic:")
generic_label.grid(column=2, row=1)

generic_entry = tk.Entry(content)
generic_entry.grid(column=2, row=2)

browse_generic_button = tk.Button(content, text="Browse", command=browse_generic_file)
browse_generic_button.grid(column=2, row=3)

topic_label = tk.Label(content, text="Topic:")
topic_label.grid(column=2, row=4)

topic_entry = tk.Entry(content)
topic_entry.grid(column=2, row=5)

topic_button = tk.Button(content, text="Browse", command=browse_topic_file)
topic_button.grid(column=2, row=6)


brand_name_label = tk.Label(content, text="Brand name:")
brand_name_label.grid(column=2, row=7)

brand_name_entry= tk.Entry(content)
brand_name_entry.grid(column=2, row=8)

brand_name_button = tk.Button(content, text="Browse", command=browse_brand_name_file)
brand_name_button.grid(column=2, row=9)


exact_label = tk.Label(content, text="Exact:")
exact_label.grid(column=2, row=10)

exact_entry= tk.Entry(content)
exact_entry.grid(column=2, row=11)

exact_button = tk.Button(content, text="Browse", command=browse_exact_file)
exact_button.grid(column=2, row=12)


partial_label = tk.Label(content, text="Partial:")
partial_label.grid(column=2, row=13)

partial_entry= tk.Entry(content)
partial_entry.grid(column=2, row=14)

partial_button = tk.Button(content, text="Browse", command=browse_partial_file)
partial_button.grid(column=2, row=15)


spam_label = tk.Label(content, text="Spam:")
spam_label.grid(column=2, row=16)

spam_entry= tk.Entry(content)
spam_entry.grid(column=2, row=17)

spam_button = tk.Button(content, text="Browse", command=browse_spam_file)
spam_button.grid(column=2, row=18)


submits_label = tk.Label(content, text="Submits:")
submits_label.grid(column=2, row=19)

submits_entry= tk.Entry(content)
submits_entry.grid(column=2, row=20)

submits_button = tk.Button(content, text="Browse", command=browse_submits_file)
submits_button.grid(column=2, row=21)


domains_label = tk.Label(content, text="Domains:")
domains_label.grid(column=2, row=22)

domains_entry= tk.Entry(content)
domains_entry.grid(column=2, row=23)

domains_button = tk.Button(content, text="Browse", command=browse_domain_file)
domains_button.grid(column=2, row=24)

# Column 3
do_not_make_analyzing_of_ahrefs_label = tk.Label(content, text="Не робити скрапінг ahrefs")
do_not_make_analyzing_of_ahrefs_label.grid(column=3, row=1)

do_not_make_analyzing_of_ahrefs_checkbox_var = tk.IntVar()
do_not_make_analyzing_of_ahrefs_entry = tk.Checkbutton(content, variable=do_not_make_analyzing_of_ahrefs_checkbox_var)
do_not_make_analyzing_of_ahrefs_entry.grid(column=3, row=2)

do_not_make_request_to_data_for_seo_label = tk.Label(content, text="Не робити запити на датасео")
do_not_make_request_to_data_for_seo_label.grid(column=3, row=3)

do_not_make_request_to_data_for_seo_label_checkbox_var = tk.IntVar()
do_not_make_request_to_data_for_seo_entry = tk.Checkbutton(content, variable=do_not_make_request_to_data_for_seo_label_checkbox_var)
do_not_make_request_to_data_for_seo_entry.grid(column=3, row=4)


data_for_seo_type_label = tk.Label(content, text="Тип перевірки:")
data_for_seo_type_label.grid(column=3, row=5)

data_for_seo_type_var = tk.StringVar(content)
data_for_seo_type_var.set("Regular") # default value

data_for_seo_type_opt = tk.OptionMenu(content, data_for_seo_type_var, "Regular", "Live")
data_for_seo_type_opt.grid(column=3, row=6)

check_indexing_only_label = tk.Label(content, text="Check Indexing Only:")
check_indexing_only_label.grid(column=3, row=7)

check_indexing_only_entry= tk.Entry(content)
check_indexing_only_entry.grid(column=3, row=8)

check_indexing_only_button = tk.Button(content, text="Browse", command=browse_check_indexing_only_file)
check_indexing_only_button.grid(column=3, row=9)



def generate_tasks(domains, branded, exact, generic, partial, topical, spam, submits, check_indexing_only):
    tasks = []

    for index, _domain in domains.iterrows():
        key_exists = any(_domain["Cluster"] == task.get("Cluster") and _domain["Mode"] == task.get("Mode")  for task in tasks)


        domain = _domain.to_dict()
        task = {}
        if not key_exists:
            task['Cluster'] = domain.pop('Cluster') if not pd.isna(domain.get('Cluster')) else 'Undefined'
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
                task['Mode'] = domain.pop('Mode')
                tasks.append(task) 
            else:
                del domain['Cluster']
                del domain['Mode']
                current_task['Domains'].append(domain)

    branded['Cluster'] = branded['Cluster'].fillna('Unknown')
    all_branded_dict = branded.groupby('Cluster')['Branded'].agg(list).to_dict()

    exact['Cluster'] = exact['Cluster'].fillna('Unknown')
    all_exact_dict = exact.groupby('Cluster')['Exact'].agg(list).to_dict()

    generic['Cluster'] = generic['Cluster'].fillna('Unknown')
    all_generic_dict = generic.groupby('Cluster')['Generic'].agg(list).to_dict()

    partial['Cluster'] = partial['Cluster'].fillna('Unknown')
    all_partial_dict = partial.groupby('Cluster')['Partial'].agg(list).to_dict()

    topical['Cluster'] = topical['Cluster'].fillna('Unknown')
    all_topical_dict = topical.groupby('Cluster')['Topicals'].agg(list).to_dict()

    spam['Cluster'] = spam['Cluster'].fillna('Unknown')
    all_spam_dict = spam.groupby('Cluster')['Spam'].agg(list).to_dict()

    submits['Cluster'] = submits['Cluster'].fillna('Unknown')
    all_submits_dict = submits.groupby('Cluster')['Submits'].agg(list).to_dict()

    check_indexing_only['Cluster'] = check_indexing_only['Cluster'].fillna('Unknown')
    all_check_indexing_only_dict = check_indexing_only.groupby('Cluster')['Check Indexing Only'].agg(list).to_dict()

    for task in tasks:
        if task['Cluster'] in all_branded_dict:
            task['Branded'] = all_branded_dict[task['Cluster']]
        task['Branded'] = list(set(task.get('Branded', [])))
        task['Branded'] += all_branded_dict.get('Unknown', [])

    for task in tasks:
        if task['Cluster'] in all_exact_dict:
            task['Exact'] = all_exact_dict[task['Cluster']]
        task['Exact'] = list(set(task.get('Exact', [])))
        task['Exact'] += all_exact_dict.get('Unknown', [])

    for task in tasks:
        if task['Cluster'] in all_generic_dict:
            task['Generic'] = all_generic_dict[task['Cluster']]
            task['Generic'] += all_generic_dict.get('Unknown', [])

        task['Generic'] = list(set(task.get('Generic', [])))
    for task in tasks:
        if task['Cluster'] in all_partial_dict:
            task['Partial'] = all_partial_dict[task['Cluster']]
        task['Partial'] = list(set(task.get('Partial', [])))
        task['Partial'] += all_partial_dict.get('Unknown', [])

    for task in tasks:
        if task['Cluster'] in all_topical_dict:
            task['Topicals'] = all_topical_dict[task['Cluster']]
        task['Topicals'] = list(set(task.get('Topicals', [])))
        task['Topicals'] += all_topical_dict.get('Unknown', [])

    for task in tasks:
        if task['Cluster'] in all_spam_dict:
            task['Spam'] = all_spam_dict[task['Cluster']]
        task['Spam'] = list(set(task.get('Spam', [])))
        task['Spam'] += all_spam_dict.get('Unknown', [])

    for task in tasks:
        if task['Cluster'] in all_submits_dict:
            task['Submits'] = all_submits_dict[task['Cluster']]
        task['Submits'] = list(set(task.get('Submits', [])))
        task['Submits'] += all_submits_dict.get('Unknown', [])

    for task in tasks:
        if task['Cluster'] in all_check_indexing_only_dict:
            task['Check Indexing Only'] = all_check_indexing_only_dict[task['Cluster']]
        task['Check Indexing Only'] = list(set(task.get('Check Indexing Only', [])))
        task['Check Indexing Only'] += all_check_indexing_only_dict.get('Unknown', [])
    


    return tasks 
    print(tasks)

def get_domains_from_check_indexing_only(check_indexing_df: pd.DataFrame):
    check_indexing_df = check_indexing_df.rename(columns= {'Check Indexing Only': "Referring page URL"} )
    check_indexing_df['Cluster'] = check_indexing_df['Cluster'].fillna('Unknown')
    return check_indexing_df

def run_scrapping():

    root_folder_name = root_folder_entry.get()
    do_not_make_analyzing_of_ahrefs = do_not_make_analyzing_of_ahrefs_checkbox_var.get()
    do_not_make_request_to_data_for_seo = do_not_make_request_to_data_for_seo_label_checkbox_var.get()
    cookies_file = cookies_entry.get()
    user_agent = user_agent_entry.get()
    # sec_ch_ua = sec_ch_ua_entry.get()
    
    generic_path = generic_entry.get()
    brand_name_path = brand_name_entry.get()
    exact_path = exact_entry.get()
    partial_path = partial_entry.get()
    topic_path = topic_entry.get()
    domains_path = domains_entry.get()
    spam_path = spam_entry.get()
    submits_path = submits_entry.get()
    seo_login = seo_login_entry.get().strip()
    seo_pass = seo_pass_entry.get()
    check_indexing_only_path =check_indexing_only_entry.get()
    data_for_seo_type = data_for_seo_type_var.get()

    
    try:
        domains = read_csv(domains_path, names=['Cluster', 'URL', 'Mode', 'Links'], sep=";",usecols=[0,1,2,3]) if os.path.exists(domains_path) else pd.DataFrame(columns=['Cluster', 'URL', 'Mode', 'Links'])
    except:
        domains = read_csv(domains_path, names=['Cluster', 'URL', 'Mode', 'Links'], sep=",",usecols=[0,1,2,3]) if os.path.exists(domains_path) else pd.DataFrame(columns=['Cluster', 'URL', 'Mode', 'Links'])
    topicals = read_csv(topic_path, names=['Cluster', 'Topicals'], sep=";",usecols=[0,1]) if os.path.exists(topic_path) else pd.DataFrame(columns=['Cluster', 'Topicals'])
    partial = read_csv(partial_path, names=['Cluster','Partial'], sep=";",usecols=[0,1]) if os.path.exists(partial_path) else pd.DataFrame(columns=['Cluster','Partial'])
    exact = read_csv(exact_path, names=['Cluster','Exact'], sep=";",usecols=[0,1]) if os.path.exists(exact_path) else pd.DataFrame(columns=['Cluster','Exact'])
    branded = read_csv(brand_name_path, names=['Cluster', 'Branded'], sep=";",usecols=[0,1]) if os.path.exists(brand_name_path) else pd.DataFrame(columns=['Cluster', 'Branded'])
    generic = read_csv(generic_path, names=['Cluster', 'Generic'], sep=";",usecols=[0,1]) if os.path.exists(generic_path) else pd.DataFrame(columns=['Cluster', 'Generic'])
    spam = read_csv(spam_path, names=['Cluster', 'Spam'], sep=";",usecols=[0,1]) if os.path.exists(spam_path) else pd.DataFrame(columns=['Cluster', 'Spam'])
    submits = read_csv(submits_path, names=['Cluster', 'Submits'], sep=";",usecols=[0,1]) if os.path.exists(submits_path) else pd.DataFrame(columns=['Cluster', 'Submits'])
    check_indexing_only = read_csv(check_indexing_only_path, names=['Cluster', 'Check Indexing Only'], sep=";",usecols=[0,1]) if os.path.exists(check_indexing_only_path) else pd.DataFrame(columns=['Cluster', 'Check Indexing Only'])

    folder_name = "Softacom"
    # domains = read_csv(f'{folder_name}/domains.csv', names=['Cluster', 'URL', 'Mode', 'Links'], sep=";",usecols=[0,1,2,3]) if os.path.exists(f'{folder_name}/domains.csv') else pd.DataFrame(columns=['Cluster', 'URL', 'Mode', 'Links'])
    # topicals = read_csv(f'{folder_name}/topical-words.csv', names=['Cluster', 'Topicals'], sep=";",usecols=[0,1]) if os.path.exists(f'{folder_name}/topical-words.csv') else pd.DataFrame(columns=['Cluster', 'Topicals'])
    # partial = read_csv(f'{folder_name}/partial.csv', names=['Cluster','Partial'], sep=";",usecols=[0,1]) if os.path.exists(f'{folder_name}/partial.csv') else pd.DataFrame(columns=['Cluster','Partial'])
    # exact = read_csv(f'{folder_name}/exact.csv', names=['Cluster','Exact'], sep=";",usecols=[0,1]) if os.path.exists(f'{folder_name}/exact.csv') else pd.DataFrame(columns=['Cluster','Exact'])
    # branded = read_csv(f'{folder_name}/branded.csv', names=['Cluster', 'Branded'], sep=";",usecols=[0,1]) if os.path.exists(f'{folder_name}/branded.csv') else pd.DataFrame(columns=['Cluster', 'Branded'])
    # generic = read_csv(f'{folder_name}/generic.csv', names=['Cluster', 'Generic'], sep=";",usecols=[0,1]) if os.path.exists(f'{folder_name}/generic.csv') else pd.DataFrame(columns=['Cluster', 'Generic'])
    # spam = read_csv(f'{folder_name}/spam.csv', names=['Cluster', 'Spam'], sep=";",usecols=[0,1]) if os.path.exists(f'{folder_name}/spam.csv') else pd.DataFrame(columns=['Cluster', 'Spam'])
    # submits = read_csv(f'{folder_name}/submits.csv', names=['Cluster', 'Submits'], sep=";",usecols=[0,1]) if os.path.exists(f'{folder_name}/submits.csv') else pd.DataFrame(columns=['Cluster', 'Submits'])
    # check_indexing_only = read_csv(f'{folder_name}/check_indexing_only.csv', names=['Cluster', 'Check Indexing Only'], sep=";",usecols=[0,1]) if os.path.exists(f'{folder_name}/check_indexing_only.csv') else pd.DataFrame(columns=['Cluster', 'Check Indexing Only'])
    seo_login='alekcey.tkachov@gmail.com'
    seo_pass='bec3dd817235f3e7'
    root_folder_name = f'{folder_name}_res'
    # cookies_file = 'fetcher/cookies.json'
    # domains_path = f'{folder_name}/domains.csv'
    # user_agent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36"
    # sec_ch_ua = """0.0\", \"Google Chrome\";v=\"133.0.6943.127\", \"Chromium\";v=\"133.0.6943.127\""""


    tasks = generate_tasks(domains, branded, exact, generic, partial, topicals, spam, submits, check_indexing_only)
    text = 'Finished'
    if check_indexing_only.empty:
        with open(cookies_file) as f:
            cookie = json.load(f)
        cookies = {}
        for item in cookie:
            cookies[item['name']] = item['value']
        headers = {**CustomHeaderGenerator(user_agent=user_agent).get_headers(country_code='ua', cookies=cookies)}
        headers.pop('Referer', '')
    if len(domains) > 0:
        # driver = get_driver(email, password, get_ahrefs_extra_link)
        len_tasks = len(tasks)
        try:
            for i, task in enumerate(tasks):
                cluster = task['Cluster']
                mode = task['Mode']
                domains = task['Domains']
                spam = task['Spam']
                submits = task['Submits']
                check_indexing_only = task['Check Indexing Only']

                root_folder_name_1 = os.path.join(root_folder_name, cluster)

                error_links = []
                

                if not do_not_make_analyzing_of_ahrefs and not do_not_make_request_to_data_for_seo: 
                    
                    executor = AhrefsPlusDataForSeo(first_layer_links=domains,
                                                    root_folder=root_folder_name_1, 
                                                    mode=mode,
                                                    topicals=topicals,
                                                    partial=partial,
                                                    exact=exact,
                                                    branded=branded,
                                                    generic=generic,
                                                    root_folder_name_1=root_folder_name_1,
                                                    cluster=cluster,
                                                    spam=spam,
                                                    submits=submits,
                                                    seo_login=seo_login,
                                                    seo_pass=seo_pass,
                                                    cookies=cookies,
                                                    user_agent=user_agent,
                                                    # sec_ch_ua=sec_ch_ua,
                                                    check_indexing_only=check_indexing_only,
                                                    headers=headers,
                                                    data_for_seo_type=data_for_seo_type
                                                    )
                elif not do_not_make_analyzing_of_ahrefs: 
                    executor = AhrefsFetcher(first_layer_links=domains,
                                            root_folder=root_folder_name_1, 
                                            mode=mode,
                                            topicals=topicals,
                                            partial=partial,
                                            exact=exact,
                                            branded=branded,
                                            generic=generic,
                                            root_folder_name_1=root_folder_name_1,
                                            cluster=cluster,
                                            spam=spam,
                                            submits=submits,
                                            seo_login=seo_login,
                                            seo_pass=seo_pass,
                                            cookies=cookies,
                                            user_agent=user_agent,
                                            # sec_ch_ua=sec_ch_ua,
                                            check_indexing_only=check_indexing_only,
                                            headers = headers,
                                            data_for_seo_type=data_for_seo_type
                                            )
                elif not do_not_make_request_to_data_for_seo:
                    executor = DataForSeo(first_layer_links = domains,
                                        seo_login=seo_login,
                                            seo_pass=seo_pass,
                                            root_folder = root_folder_name_1,
                                            cluster=cluster,
                                            data_for_seo_type=data_for_seo_type)
                else: 
                    # default executor to analyze 
                    executor = AhrefsPlusDataForSeo(first_layer_links=domains,
                                                    root_folder=root_folder_name_1, 
                                                    mode=mode,
                                                    topicals=topicals,
                                                    partial=partial,
                                                    exact=exact,
                                                    branded=branded,
                                                    generic=generic,
                                                    root_folder_name_1=root_folder_name_1,
                                                    cluster=cluster,
                                                    spam=spam,
                                                    submits=submits,
                                                    seo_login=seo_login,
                                                    seo_pass=seo_pass,
                                                    cookies=cookies,
                                                    user_agent=user_agent,
                                                    # sec_ch_ua=sec_ch_ua,
                                                    check_indexing_only=check_indexing_only,
                                                    headers = headers,
                                                    data_for_seo_type=data_for_seo_type
                                                    )
                if not ( do_not_make_request_to_data_for_seo and do_not_make_analyzing_of_ahrefs):
                    executor.fetch()
                
                if len_tasks == i+1 or tasks[i+1]['Cluster'] != cluster:
                    _domains = []
                    for task in tasks:
                        if task['Cluster'] == cluster:
                            for d in task['Domains']:
                                _domains.append(d['URL'])
                                if not pd.isna(d['Links']):
                                    _domains.append(d['Links'])
                    _domains = list(set(_domains))
                    executor.make_analyzer(_domains, not do_not_make_request_to_data_for_seo)
                executor.save_to_file(domains_path)
        except InvalidCookiesException:
            text = "ОШИБКА \nНеобходимо обновить куки"
    if (not do_not_make_request_to_data_for_seo and not check_indexing_only.empty and do_not_make_analyzing_of_ahrefs):
        domains = get_domains_from_check_indexing_only(check_indexing_only)
        cluster = "Undefined"

        executor = DataForSeo(first_layer_links = domains,
                                seo_login=seo_login,
                                seo_pass=seo_pass,
                                root_folder = root_folder_name,
                                cluster=cluster,
                                data_for_seo_type=data_for_seo_type)
        executor.fetch()
        executor.save_to_file(check_indexing_only_path)

    show_popup(text)

login_button = tk.Button(content, text="Run scrapping", command=run_scrapping)
login_button.grid(column=2, row=25)

for i in range(columns):
    root.grid_columnconfigure(i, weight=1)
root.grid_rowconfigure(0, weight=1)

root.mainloop()