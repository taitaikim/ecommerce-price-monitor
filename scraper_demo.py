"""
Price Monitor Demo (product-style)
Target : books.toscrape.com (공개 연습 사이트, 법적으로 안전)
Extract: title, price, availability, rating
Output : Google Sheets (gspread + service account)

기능:
  - 페이지 수 자동 감지 (더 이상 3페이지 고정 아님, 카탈로그 끝까지 스캔)
  - 이전 실행 스냅샷과 비교해 NEW / 가격 상승 / 가격 하락 / 변동없음 태깅
  - 최저가 상품, 5점 만점 상품 하이라이트
  - "Run Log" 탭에 실행 기록 누적 (모니터링 이력처럼 보이게)

이 스크립트는 실행 로그 자체가 "화면 녹화용 자막" 역할을 하도록
print() 메시지를 [STEP n] 형태로 넣어뒀습니다.
"""

import time
import datetime
import requests
from bs4 import BeautifulSoup
import gspread
from google.oauth2.service_account import Credentials

BASE_URL = "http://books.toscrape.com/catalogue/page-{}.html"
MAX_PAGES = 60  # 안전장치. 실제로는 마지막 페이지(404)에서 자동으로 멈춤

SERVICE_ACCOUNT_FILE = "credentials.json"   # 구글 클라우드 서비스 계정 키 파일
SPREADSHEET_NAME = "Book Price Monitor Demo"  # 구글시트 이름과 정확히 일치해야 함
LOG_SHEET_TITLE = "Run Log"

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

COLOR_BEST_DEAL = {"red": 0.80, "green": 0.94, "blue": 0.80}   # 연한 초록
COLOR_TOP_RATED = {"red": 1.00, "green": 0.95, "blue": 0.70}   # 연한 골드
COLOR_PRICE_UP = {"red": 1.00, "green": 0.85, "blue": 0.85}    # 연한 빨강
COLOR_PRICE_DOWN = {"red": 0.80, "green": 0.94, "blue": 0.80}  # 연한 초록
COLOR_NEW = {"red": 0.80, "green": 0.88, "blue": 1.00}         # 연한 파랑
COLOR_HEADER_BG = {"red": 0.20, "green": 0.25, "blue": 0.33}
COLOR_WHITE = {"red": 1, "green": 1, "blue": 1}
COLOR_SUBHEADER_BG = {"red": 0.90, "green": 0.90, "blue": 0.90}

BANNER_PREFIX = "Last updated:"


def parse_price(price_text):
    """'£51.77' -> 51.77 (파싱 실패 시 None)"""
    if price_text is None:
        return None
    cleaned = str(price_text).replace("£", "").replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def scrape_books():
    print("[STEP 1] Connecting to target site: books.toscrape.com")
    all_books = []
    page = 1

    while page <= MAX_PAGES:
        url = BASE_URL.format(page)
        print(f"[STEP 2] Scraping page {page} ...")

        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            print(f"  -> page {page} not found, reached end of catalogue.")
            break
        response.encoding = "utf-8"  # 서버가 헤더에 charset을 명시하지 않아 £ 등이 깨지는 것 방지

        soup = BeautifulSoup(response.text, "html.parser")
        articles = soup.select("article.product_pod")
        if not articles:
            break

        for article in articles:
            title = article.h3.a["title"]
            price_text = article.select_one("p.price_color").text.strip()
            availability = article.select_one("p.instock.availability").text.strip()
            rating_class = article.select_one("p.star-rating")["class"]
            rating_word = [c for c in rating_class if c != "star-rating"][0]
