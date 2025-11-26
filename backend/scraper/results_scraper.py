import time

import requests
import urllib3
from bs4 import BeautifulSoup

from scraper.results_parser import Parser
from scraper.image_to_text import ImageToText
from app.exceptions import InvalidUSNException, InvalidCaptchaException, InvalidResultURLException


class Scrape:
    def __init__(self, result_link, semester):
        urllib3.disable_warnings()
        self.Extractor = ImageToText()
        self.base = "https://results.vtu.ac.in"
        self.code = result_link
        self.link = self.base+self.code+"/index.php"
        self.sem = semester
        self.base_dir = f".semester_{semester}"

    def __get_captcha(self, session, soup):
        img = soup.find("img", attrs={"alt": "CAPTCHA code"})
        if not img:
            return ""
        image = session.get(self.base+img["src"], verify=False)
        return self.Extractor.extract(image.content)

    @staticmethod
    def __get_token(soup):
        inp  = soup.find("input", attrs={"name": "Token"})
        return inp.get("value") if inp else ""

    def __build_payload(self, session, page, usn):
        soup = BeautifulSoup(page.text, "html.parser")
        return {
            "captchacode": self.__get_captcha(session, soup),
            "Token": self.__get_token(soup),
            "lns": usn,
        }

    @staticmethod
    def __is_valid_result(page):
        soup = BeautifulSoup(page, "html.parser")
        alert = soup.find("script").get_text().strip().split(";")[0]
        if "Invalid captcha" in alert:
            raise InvalidCaptchaException("Invalid captcha")
        if "Invalid USN Format.." in alert:
            raise InvalidUSNException("Invalid USN Format")
        if "University Seat Number is not available or Invalid" in alert:
            raise InvalidUSNException("Invalid USN")
        inps = len(soup.find_all("input", attrs={"name": "Token"}))
        return not inps and len(page.lstrip().rstrip()) > 200

    def get_result(self, usn, max_retries=20):
        session = requests.session()
        for i in range(max_retries):
            try:
                index_page = session.get(self.link, verify=False)
                if index_page.status_code == 404:
                    raise InvalidResultURLException("Invalid Result URL provided.")

                payload = self.__build_payload(session, index_page, usn)

                resp = session.post(self.base+self.code+"/resultpage.php", data=payload, verify=False)
                if self.__is_valid_result(resp.text):
                    return resp.text, Parser().parse_result(resp.text)
                if i % 5 == 0:
                    time.sleep(2)
            except InvalidCaptchaException:
                continue
        raise RuntimeError("Max retries exceeded")
