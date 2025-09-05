import pickle
import shutil
from typing import Literal
from scrapping.utils.driver import create_webdriver_instance
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import os
import re
from selenium.common.exceptions import TimeoutException
import pandas as pd

from time import sleep
TIMEOUT = 120*5

class UnableCookieLogging(Exception):
    pass

def create_base_dirs(link, mode, root_folder: str = 'downloads'):
    _link = link.replace('http://', '').replace('https://', '').replace('/','_')
    os.makedirs(os.path.join(os.getcwd(), root_folder, _link, mode), exist_ok=True)
    os.makedirs(os.path.join(os.getcwd(), root_folder,_link, 'redirect'), exist_ok=True)
    os.makedirs(os.path.join(os.getcwd(), root_folder,_link, 'result'), exist_ok=True)

def get_driver( email: str, password: str, get_ahrefs_extra_link):
    driver: WebDriver = create_webdriver_instance()
    try:
        login_with_cookies(driver)
    except UnableCookieLogging:
        login(driver, email, password, get_ahrefs_extra_link)
    return driver

def start_scraper(first_layer_links: str | list, driver: WebDriver, root_folder, mode) -> list:
    
    error_links = []

    try:
        for domain in first_layer_links:
            first_layer_link = domain['URL']
            parent_link = domain['Links']
            create_base_dirs(first_layer_link, mode, root_folder)
            try:
                first_layer_redirected_links = parse(driver, first_layer_link, first_layer_link, root_folder, mode)
                for second_layer_link in first_layer_redirected_links:
                    for third_layer_link in parse(driver,  second_layer_link, first_layer_link, root_folder, "exact"):
                        parse(driver,  third_layer_link, first_layer_link, root_folder, "exact")
            # save_cookies(driver)
                concat_files_in_folder(first_layer_link, mode, first_layer_link, root_folder)
                if not pd.isna(parent_link):
                    join_files_by_parent_link(root_folder, first_layer_link, parent_link)
                print(f"Crawling {first_layer_link} was finished")
            except FileNotFoundError:
                error_links.append(first_layer_link)
                continue
    finally:
        return error_links

def parse(driver, link, base_url, root_folder, mode):
    search_and_save_backlink(driver, link, base_url, root_folder, mode)
    return get_redirected_links(driver, link, base_url, root_folder, mode)

def login(driver: WebDriver, email: str, password: str, get_ahrefs_extra_link):
    try:
        driver.get('https://app.ahrefs.com/user/login')
        pass_cloudflair(driver, 'https://app.ahrefs.com/')
        WebDriverWait(driver, timeout=10).until(EC.presence_of_element_located((By.XPATH, '//div[contains(@class,"loginForm")]//input[@type="email"]')))
        driver.find_element(By.XPATH, '//input[@type="email"]').send_keys(email)
        sleep(1)
        driver.find_element(By.XPATH, '//input[@type="password"]').send_keys(password)
        driver.find_element(By.XPATH, '//div[contains(@class, "checkboxFillParent")]').click()
        sleep(2)
        driver.find_element(By.XPATH, '//button[@type="submit"]').click()
        try:
            for _ in range(2):
                try:
                    WebDriverWait(driver, timeout=5).until(EC.presence_of_element_located((By.XPATH, '//h2[@id="challenge-running"]')))
                    pass_cloudflair(driver, 'verification-required')
                except Exception:
                    pass
        except:
            pass
        try:
            WebDriverWait(driver, timeout=5).until(EC.visibility_of_element_located((By.XPATH, '//h1[contains(text(),"Confirm your sign-in")]')))
            verified_link = get_ahrefs_extra_link()
            driver.get(verified_link)
            pass_cloudflair(driver, 'dashboard')
        except:
            pass
        WebDriverWait(driver, timeout=5).until(EC.url_contains('dashboard') or EC.visibility_of_element_located((By.XPATH, "//div[contains(@class, 'projectsContent')]")))
        save_cookies(driver)
        print("Authenticated!")
        sleep(2)
    except Exception as ex:
        print(ex)

def save_cookies(driver: WebDriver):
    cookies = driver.get_cookies()
    pickle.dump(cookies, open(
                'scrapping/utils/cookies.pkl', "wb"))
    
def get_shadow_root(driver, element) -> WebDriver:
    return driver.execute_script('return arguments[0].shadowRoot', element)
    
def pass_cloudflair(driver: WebDriver, expected_link, forced=False):
    try:
        if not forced:
            WebDriverWait(driver, timeout=2).until(EC.visibility_of_element_located((By.XPATH, '//h2[@id]')))
        original_window = driver.current_window_handle
        driver.switch_to.new_window('tab')
        try:
            driver.execute_script("window.scrollTo(0, 200)")
            print(driver.page_source)

            shadow_host = driver.find_element(By.TAG_NAME, 'privacy-sandbox-notice-dialog-app')
            button = get_shadow_root(driver, shadow_host).find_element(By.XPATH, '//cr-button[@id="ackButton"]').click()
        except:
            pass
        new_window = driver.current_window_handle
        driver.get("https://app.ahrefs.com/")
        count = 0
        sleep(7)
        if expected_link in driver.current_url:
            driver.switch_to.window(original_window)
            driver.close()
            driver.switch_to.window(new_window)
        else:
            driver.close()
            driver.switch_to.window(original_window)
            driver.refresh()
            if expected_link not in driver.current_url:
                if count > 3:
                    pass
                else:
                    count += 1
                    pass_cloudflair(driver, expected_link)
                    
    except Exception as ex:
        t = 1

def login_with_cookies(driver: WebDriver):
    try:
        driver.get('https://app.ahrefs.com')
        cookies = pickle.load(
            open('scrapping/utils/cookies.pkl', "rb"))
        for cookie in cookies:
            for key, value in cookie.copy().items():
                if not value:
                    cookie.pop(key)
                if value == 'lax':
                    cookie[key] = "Lax"
            driver.add_cookie(cookie)
        driver.get('https://app.ahrefs.com')
        pass_cloudflair(driver, 'dashboard', True)
        # sleep()
        if "dashboard" not in driver.current_url:
            raise UnableCookieLogging
    except Exception as ex:
        raise UnableCookieLogging

def search_and_save_backlink(driver: WebDriver, link: str, base_url: str, root_folder, mode):
    # driver.get(f"https://app.ahrefs.com/v2-site-explorer/backlinks?anchorRules=&bestFilter=all&domainNameRules=&followType=all&grouping=one-per-domain&highlightChanges=30d&history=all&limit=100&mode=exact&offset=0&refPageAuthorRules=&refPageTitleRules=&refPageUrlRules=&sort=traffic&sortDirection=desc&surroundingRules=&target={link}&targetUrlRules=")
    driver.get(f"https://app.ahrefs.com/v2-site-explorer/backlinks?anchorRules=&bestFilter=all&domainNameRules=&followType=all&grouping=one-per-domain&highlightChanges=30d&history=all&limit=100&mode={mode}&offset=0&refPageAuthorRules=&refPageTitleRules=&refPageUrlRules=&sort=traffic&sortDirection=desc&surroundingRules=&target={link}&targetUrlRules=")
    pass_cloudflair(driver, 'backlinks')
    WebDriverWait(driver, timeout=TIMEOUT).until(EC.visibility_of_all_elements_located((By.XPATH, '//div[contains(@class, "scrollableBox")]//tbody[contains(@class,"tbody")]//tr')))
    links = driver.find_element(By.XPATH, '//div[contains(@class, "totalResults")]/div/div').text.replace(',','').split()
    count_links = int(links[0]) if links else 0
    if count_links > 0:
        print(f'Backlink data by link {link} found')
        press_export_button(driver)
        move_last_downloaded_file_to_correct_directory(mode, base_url, mode, root_folder)

def press_export_button(driver: WebDriver) -> None:
    driver.find_element(By.XPATH, '//div[contains(@class, "headerRightSection")]//div[contains(@class, "inlineRowWrap")]/div/button[contains(@class, "button")]').click()
    WebDriverWait(driver, timeout=TIMEOUT).until(EC.visibility_of_element_located((By.XPATH, '//span[contains(text(), "All")]/preceding-sibling::div')))
    driver.find_element(By.XPATH, '//span[contains(text(), "All")]/preceding-sibling::div').click()
    driver.find_element(By.XPATH, '//span[contains(text(), "CSV (UTF-16, best for Excel)")]/preceding-sibling::div').click()
    driver.find_element(By.XPATH, '(//div[contains(@class, "modalFooter")]//button)[1]').click()
    sleep(20)
    WebDriverWait(driver, timeout=TIMEOUT).until(EC.invisibility_of_element_located((By.XPATH, '//div[@role="dialog"]')))
    print('Data exported')
    sleep(20)

def get_redirected_links(driver: WebDriver, link, base_url, root_folder: str, mode) -> list:
    # driver.get(f"https://app.ahrefs.com/v2-site-explorer/backlinks?anchorRules=&backlinkType=redirect&bestFilter=all&domainNameRules=&followType=all&grouping=one-per-domain&highlightChanges=30d&history=all&limit=100&mode={mode}&offset=0&refPageAuthorRules=&refPageTitleRules=&refPageUrlRules=&sort=traffic&sortDirection=desc&surroundingRules=&target={link}&targetUrlRules=")
    driver.get(f"https://app.ahrefs.com/v2-site-explorer/backlinks?anchorRules=&backlinkType=redirect&bestFilter=all&domainNameRules=&followType=all&grouping=one-per-domain&highlightChanges=30d&history=all&limit=100&mode={mode}&offset=0&refPageAuthorRules=&refPageTitleRules=&refPageUrlRules=&sort=traffic&sortDirection=desc&surroundingRules=&target={link}&targetUrlRules=")
    pass_cloudflair(driver, 'backlinks')
    WebDriverWait(driver, timeout=TIMEOUT).until(EC.visibility_of_all_elements_located((By.XPATH, '//div[contains(@class, "scrollableBox")]//tbody[contains(@class,"tbody")]//tr')))
    links = driver.find_element(By.XPATH, '//div[contains(@class, "totalResults")]/div/div').text.replace(',','').split()
    count_links = int(links[0]) if links else 0
    urls = []
    if count_links > 0:
        print(f'Redirected links by link {link} found')
        press_export_button(driver)
        move_last_downloaded_file_to_correct_directory('redirect', base_url,mode, root_folder)
        file = get_last_downladed_file_from_directory('redirect', base_url, root_folder)
        urls = get_urls_from_file(file)
    print("get_redirected_links: ", base_url, " ", urls)
    return urls

def move_last_downloaded_file_to_correct_directory(type: Literal["exact", "redirect", "subdomains", "path"], base_url: str,mode, root_folder: str = 'downloads') -> None:
    """
    Moves last downloaded file to the correct directory;\n
    Returns path of file;\n
    If file path is "exact, subdomains" - it will we renamed to domain name.
    """
    _base_url = base_url.replace('http://', '').replace('https://', '').replace('/','_')
    base_download_path = os.path.join(os.getcwd(), root_folder)
    # if not os.path.exists(os.path.join(base_download_path, base_url)): 
    # os.makedirs(os.path.join(base_download_path, base_url), exist_ok=True)
    try:
        base_path = os.path.join(base_download_path)
        files = [file for file in os.listdir(base_path) 
            if os.path.isfile(os.path.join(base_path, file))]
        paths = [os.path.join(base_path, basename) for basename in files]
        latest_file =  max(paths, key=os.path.getctime)
        if type == mode:
            file_path = shutil.move(latest_file, os.path.join(base_path, _base_url, mode))
            renamed_file_name = str(file_path)[:str(file_path).find('-backlinks')]
            renamed_file_name = str(file_path).replace(str(file_path)[str(file_path).find('-backlinks') : str(file_path).rfind('.')], "")
            os.rename(file_path, renamed_file_name)
        elif type == "redirect":
            file_path = shutil.move(latest_file, os.path.join(base_path, _base_url, "redirect"))
    except:
        raise FileNotFoundError()
    
def get_last_downladed_file_from_directory(type: Literal["exact", "redirect", "subdomains", "path"], base_url, root_folder: str = 'downloads') -> str:
    _base_url = base_url.replace('http://', '').replace('https://', '').replace('/','_')
    base_path = os.path.join(os.getcwd(), root_folder,_base_url, type)
    files = [file for file in os.listdir(base_path) 
         if os.path.isfile(os.path.join(base_path, file))]
    paths = [os.path.join(base_path, basename) for basename in files]
    latest_file =  max(paths, key=os.path.getctime)
    return latest_file

def get_urls_from_file(file_path) -> list:
    try:
        df = pd.read_csv(filepath_or_buffer=file_path, sep="\t", encoding="utf-16", engine='python', index_col=False, iterator=True, chunksize=1000)
        df = pd.concat(df, ignore_index=True)
        urls = df['Referring page URL'].tolist()
        urls = [url for url in urls if url.startswith(('http://', 'https://', 'www.')) and '?' not in url]
        return urls
    except Exception as ex:
        print(ex)
        return []

def concat_files_in_folder(file_name: str, type: Literal["exact", "redirect", "subdomains", "path"], base_url: str, root_folder: str = 'downloads'):
    _base_url = base_url.replace('http://', '').replace('https://', '').replace('/','_')
    _file_name = file_name.replace('http://', '').replace('https://', '').replace('/','_')
    base_path = os.path.join(os.getcwd(), root_folder,_base_url, type)
    files = [file for file in os.listdir(base_path) 
         if os.path.isfile(os.path.join(base_path, file))]
    paths = [os.path.join(base_path, basename) for basename in files]
    all_data_frames = []
    for file in paths:
        df = pd.read_csv(filepath_or_buffer=file, sep="\t", encoding="utf-16", engine='python', index_col=False, iterator=True, chunksize=1000)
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
        all_data = all_data.drop_duplicates(subset='Referring page URL', keep="last")
    else:
        all_data = pd.DataFrame()
    try: 
        all_data.to_excel(file_path)
    except Exception as ex:
        print(ex)
        print(f'Empty data in folder: file_name={file_name}, type={type}, base_url={base_url}, root_folder={root_folder}')

def join_files_by_parent_link(root_folder, child_link, parent_link):
    base_path = os.path.join(os.getcwd(),root_folder)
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
                    result_parent_file_path = os.path.join(parent_dir_path, str(result_parent_file))
                    all_data.to_excel(result_parent_file_path, index=True)
                else:
                    shutil.copy(child_file_path, parent_dir_path)
        shutil.rmtree(os.path.join(base_path, _child_link), ignore_errors=True)