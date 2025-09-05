import math
import os
from datetime import datetime, timedelta
from typing import Literal

import random_header_generator.ua_generator
import requests
from bs4 import BeautifulSoup
from random_header_generator import HeaderGenerator


ROOT_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@staticmethod
def custom_check_func(successes: int, failures: int):
    """Checks for succesfully imported user agents. Will raise error or warning."""

    if successes == 0:
        # Zero user agents imported -> raise error
        raise ValueError(f"No valid user agents have been succesfully imported.")

    return


random_header_generator.ua_generator.Generator._check = custom_check_func


class CustomHeaderGenerator:
    UA_FILE_PATH = os.path.join(ROOT_PATH, ".cache", "user_agents_list.txt")

    def __init__(self, user_agent):
        os.makedirs(os.path.join(ROOT_PATH, ".cache"), exist_ok=True)
        self.session = requests.Session()
        self.user_agent = user_agent
        self.check_and_generate_ua()

    def _get_ua_from_file(self) -> list[str]:
        """
        Recieves list of User Agents from file
        """
        with open(self.UA_FILE_PATH, "r") as file:
            lines = file.readlines()
            lines = [line.strip() for line in lines]
        return lines

    def _save_ua_to_file(self, ua_list: list):
        """
        Saves list of User Agents to file
        """
        with open(self.UA_FILE_PATH, "w") as f:
            for line in ua_list:
                f.write(line + "\n")

    def get_headers(
        self, country_code: str = "de", httpVersion: Literal[1, 2] = 1, device: Literal["desktop", "mobile"] = "desktop", cookies: dict = None
    ) -> dict:
        """
        Returns a randomly selected set of headers.

        Args:
            country_code (Optional[str]): Country code to use for headers. Default is random.
            httpVersion (Optional[Literal[1, 2]]): HTTP version - 1 or 2. Default is 1.
            device (Optional[Literal["desktop", "mobile"]]): Device type - "desktop" or "mobile". Default is "desktop".
            cookies (Optional[dict]): Cookies to include in headers.

        Returns:
            dict: Dictionary containing HTTP headers.

        """
        if cookies == None:
            cookies = {}

        if country_code == "uk":
            country_code = "gb"

        if os.path.exists(self.UA_FILE_PATH) and os.path.getsize(self.UA_FILE_PATH) > 50:
            try:
                headers = HeaderGenerator("file", filename=self.UA_FILE_PATH)(
                    country=country_code,
                    httpVersion=httpVersion,
                    device=device,
                    cookies=cookies
                )

                headers.pop("Referer", None)
                headers.pop('referer', None)
                return dict(headers)
            except Exception as e:
                print(str(e))
        headers = {
            "Connection": "keep-alive",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
            "Accept-Encoding": "deflate, br;q=0.8",
            "User-Agent": "Mozilla/5.0 (iPad; CPU OS 6_0 like Mac OS X) AppleWebKit/536.26 (KHTML, like Gecko) Version/6.0 Mobile/10A5355d Safari/8536.25",
            "Accept-Language": "en,zh-CN;q=0.8,ug-CN;q=0.6,en-US;q=0.4,en-GB;q=0.3",
            "Referer": "https://www.google.com/",
        }
        return headers

    def check_and_generate_ua(self) -> None:
        """
        Check if file with UA exists, otherwise generate it
        """
        ua_list = [self.user_agent]
        self._save_ua_to_file(ua_list)
