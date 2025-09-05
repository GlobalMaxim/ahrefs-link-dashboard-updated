import zipfile
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium_stealth import stealth
from undetected_chromedriver.options import ChromeOptions
from webdriver_manager.chrome import ChromeDriverManager

import  undetected_chromedriver as uc
import os
import sys
from scrapping.utils.proxy import get_background_js, get_manifest_json
import random

def random_user_agent():
    browsers = [{'percent': 22.5, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36', 'system': 'Chrome 114.0 Win10', 'browser': 'chrome', 'version': 114.0, 'os': 'win10'}, {'percent': 12.3, 'useragent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36', 'system': 'Chrome 114.0 macOS', 'browser': 'chrome', 'version': 114.0, 'os': 'macos'}, {'percent': 7.9, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/115.0', 'system': 'Firefox 115.0 Win10', 'browser': 'firefox', 'version': 115.0, 'os': 'win10'}, {'percent': 7.0, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36', 'system': 'Chrome 115.0 Win10', 'browser': 'chrome', 'version': 115.0, 'os': 'win10'}, {'percent': 3.3, 'useragent': 'Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0', 'system': 'Firefox 115.0 Linux', 'browser': 'firefox', 'version': 115.0, 'os': 'linux'}, {'percent': 3.2, 'useragent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36', 'system': 'Chrome 114.0 Linux', 'browser': 'chrome', 'version': 114.0, 'os': 'linux'}, {'percent': 2.7, 'useragent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36', 'system': 'Chrome 115.0 macOS', 'browser': 'chrome', 'version': 115.0, 'os': 'macos'}, {'percent': 2.2, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/114.0', 'system': 'Firefox 114.0 Win10', 'browser': 'firefox', 'version': 114.0, 'os': 'win10'}, {'percent': 1.7, 'useragent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/115.0', 'system': 'Firefox 115.0 macOS', 'browser': 'firefox', 'version': 115.0, 'os': 'macos'}, {'percent': 1.5, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; rv:109.0) Gecko/20100101 Firefox/115.0', 'system': 'Firefox 115.0 Win10', 'browser': 'firefox', 'version': 115.0, 'os': 'win10'}, {'percent': 1.4, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36 Edg/114.0.1823.67', 'system': 'Edge 114.0 Win10', 'browser': 'edge', 'version': 114.0, 'os': 'win10'}, {'percent': 1.3, 'useragent': 'Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/114.0', 'system': 'Firefox 114.0 Linux', 'browser': 'firefox', 'version': 114.0, 'os': 'linux'}, {'percent': 1.2, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36 Edg/114.0.1823.82', 'system': 'Edge 114.0 Win10', 'browser': 'edge', 'version': 114.0, 'os': 'win10'}, {'percent': 1.2, 'useragent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36', 'system': 'Chrome 115.0 Linux', 'browser': 'chrome', 'version': 115.0, 'os': 'linux'}, {'percent': 1.2, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36', 'system': 'Chrome 109.0 Win10', 'browser': 'chrome', 'version': 109.0, 'os': 'win10'}, {'percent': 1.2, 'useragent': 'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0', 'system': 'Firefox 115.0 Linux', 'browser': 'firefox', 'version': 115.0, 'os': 'linux'}, {'percent': 0.9, 'useragent': 'Mozilla/5.0 (X11; Linux x86_64; rv:102.0) Gecko/20100101 Firefox/102.0', 'system': 'Firefox 102.0 Linux', 'browser': 'firefox', 'version': 102.0, 'os': 'linux'}, {'percent': 0.9, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36 Edg/115.0.1901.183', 'system': 'Edge 115.0 Win10', 'browser': 'edge', 'version': 115.0, 'os': 'win10'}, {'percent': 0.8, 'useragent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/114.0', 'system': 'Firefox 114.0 macOS', 'browser': 'firefox', 'version': 114.0, 'os': 'macos'}, {'percent': 0.6, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:102.0) Gecko/20100101 Firefox/102.0', 'system': 'Firefox 102.0 Win10', 'browser': 'firefox', 'version': 102.0, 'os': 'win10'}, {'percent': 0.6, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36 Edg/115.0.1901.188', 'system': 'Edge 115.0 Win10', 'browser': 'edge', 'version': 115.0, 'os': 'win10'}, {'percent': 0.6, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36 OPR/99.0.0.0', 'system': 'Chrome 113.0 Win10', 'browser': 'chrome', 'version': 113.0, 'os': 'win10'}, {'percent': 0.5, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36 OPR/100.0.0.0', 'system': 'Chrome 114.0 Win10', 'browser': 'chrome', 'version': 114.0, 'os': 'win10'}, {'percent': 0.5, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; rv:114.0) Gecko/20100101 Firefox/114.0', 'system': 'Firefox 114.0 Win10', 'browser': 'firefox', 'version': 114.0, 'os': 'win10'}, {'percent': 0.5, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36', 'system': 'Chrome 113.0 Win10', 'browser': 'chrome', 'version': 113.0, 'os': 'win10'}, {'percent': 0.5, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36 Edg/114.0.1823.79', 'system': 'Edge 114.0 Win10', 'browser': 'edge', 'version': 114.0, 'os': 'win10'}, {'percent': 0.5, 'useragent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/77.0.3865.75 Safari/537.36', 'system': 'Chrome 77.0 Linux', 'browser': 'chrome', 'version': 77.0, 'os': 'linux'}, {'percent': 0.4, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/116.0', 'system': 'Firefox 116.0 Win10', 'browser': 'firefox', 'version': 116.0, 'os': 'win10'}, {'percent': 0.4, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/111.0.0.0 Safari/537.36', 'system': 'Chrome 111.0 Win10', 'browser': 'chrome', 'version': 111.0, 'os': 'win10'}, {'percent': 0.4, 'useragent': 'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/114.0', 'system': 'Firefox 114.0 Linux', 'browser': 'firefox', 'version': 114.0, 'os': 'linux'}, {'percent': 0.3, 'useragent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36', 'system': 'Chrome 113.0 macOS', 'browser': 'chrome', 'version': 113.0, 'os': 'macos'}, {'percent': 0.3, 'useragent': 'Mozilla/5.0 (X11; CrOS x86_64 14541.0.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36', 'system': 'Chrome 114.0 ChromeOS', 'browser': 'chrome', 'version': 114.0, 'os': 'chromeos'}, {'percent': 0.3, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; rv:102.0) Gecko/20100101 Firefox/102.0', 'system': 'Firefox 102.0 Win10', 'browser': 'firefox', 'version': 102.0, 'os': 'win10'}, {'percent': 0.3, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; WOW64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.5666.197 Safari/537.36', 'system': 'Chrome 113.0 Win10', 'browser': 'chrome', 'version': 113.0, 'os': 'win10'}, {'percent': 0.2, 'useragent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.2 Safari/605.1.15', 'system': 'Safari 16.2 macOS', 'browser': 'safari', 'version': 16.2, 'os': 'macos'}, {'percent': 0.2, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36 Edg/114.0.1823.58', 'system': 'Edge 114.0 Win10', 'browser': 'edge', 'version': 114.0, 'os': 'win10'}, {'percent': 0.2, 'useragent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/79.0.3945.88 Safari/537.36', 'system': 'Chrome 79.0 macOS', 'browser': 'chrome', 'version': 79.0, 'os': 'macos'}, {'percent': 0.2, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36', 'system': 'Chrome 108.0 Win10', 'browser': 'chrome', 'version': 108.0, 'os': 'win10'}, {'percent': 0.2, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.0.0 Safari/537.36', 'system': 'Chrome 112.0 Win10', 'browser': 'chrome', 'version': 112.0, 'os': 'win10'}, {'percent': 0.2, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.51 Safari/537.36', 'system': 'Chrome 99.0 Win10', 'browser': 'chrome', 'version': 99.0, 'os': 'win10'}, {'percent': 0.2, 'useragent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.0.0 Safari/537.36', 'system': 'Chrome 112.0 macOS', 'browser': 'chrome', 'version': 112.0, 'os': 'macos'}, {'percent': 0.2, 'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36 Edg/114.0.1823.86', 'system': 'Edge 114.0 Win10', 'browser': 'edge', 'version': 114.0, 'os': 'win10'}, {'percent': 0.2, 'useragent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.0.0 Safari/537.36', 'system': 'Chrome 112.0 Linux', 'browser': 'chrome', 'version': 112.0, 'os': 'linux'}, {'percent': 0.2, 'useragent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36', 'system': 'Chrome 113.0 Linux', 'browser': 'chrome', 'version': 113.0, 'os': 'linux'}] 
    filtered_browsers = list(
        filter(
            lambda x: x["browser"] in ['chrome']
            and x["os"] in 'win10'
            and x["percent"] >= 0.0,
            browsers,
        )
    )
    return random.choice(filtered_browsers).get("useragent")

def get_options(root_folder='download'):
    # options = webdriver.ChromeOptions()
    options = ChromeOptions()
    options.add_argument("--start-maximized")
    # options.add_argument('--disable-notifications')
    # options.add_argument('--disable-popup-blocking')
    options.add_argument("--disable-blink-features")
    options.add_argument('--disable-blink-features=AutomationControlled')
    # options.add_argument('--use-fake-device-for-media-stream')
    # options.add_argument('--use-fake-ui-for-media-stream')
    options.add_argument("--enable-javascript")
    # options.add_experimental_option("excludeSwitches", ["enable-automation"])
    # options.add_experimental_option('useAutomationExtension', False)
    # options.add_experimental_option("prefs", { "profile.default_content_setting_values.geolocation": 1})
    # options.add_experimental_option("prefs", { "profile.default_content_setting_values.notifications": 1})
    # options.add_argument("--headless")
    ua = random_user_agent()
    ip = '185.238.214.154'
    port = '41328'
    username = "pZ7kbuMNQt4whlu"
    password = "kDvmDSLSUIhTMkC"
    options.add_argument(f"user-agent={ua}")
    # pluginfile =  sys._MEIPASS + '\\proxy_auth_plugin.zip' # 'scrapping/utils/proxy_auth_plugin.zip'
    pluginfile =  'scrapping/utils/proxy_auth_plugin.zip'
    with zipfile.ZipFile(pluginfile, 'w') as zp:
        
        zp.writestr("manifest.json", get_manifest_json())
        zp.writestr("background.js", get_background_js(ip, port, username, password))
    options.add_extension(pluginfile)

    return options, ua 

def create_webdriver_instance() -> WebDriver: 
  
    options, ua = get_options()
  
    driver = uc.Chrome(
        options=options,
        driver_executable_path=ChromeDriverManager().install()
        # command_executor='http://65.109.83.99:4444/wd/hub',
    )
    stealth(driver,
        user_agent=ua,
        languages=["ru-RU","ru","en-US", "en"],
        vendor="Google Inc.",
        platform="MacIntel",
        webgl_vendor="Intel Inc.",
        renderer="Intel Iris OpenGL Engine",
        fix_hairline=True,
        )
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})") 
    return driver