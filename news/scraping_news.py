import requests
import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
import re
import csv
import os
import logging
from selenium.common.exceptions import TimeoutException, WebDriverException
import pandas as pd

# 로깅 설정
logging.getLogger('selenium').setLevel(logging.ERROR)
logging.getLogger('urllib3').setLevel(logging.ERROR)
logging.getLogger('webdriver_manager').setLevel(logging.ERROR)

class BaseCollector:
    def __init__(self, filename):
        self.session = requests.Session()  # 세션 초기화
        self.ua = UserAgent()  # 유저 에이전트 초기화
        self.save_interval = 10  # 몇 개마다 저장할지
        self.request_count = 0  # 요청 횟수 초기화
        self.max_requests_per_session = 30  # 세션당 최대 요청 횟수
        self.session_delay = 60  # 세션 간격
        # self.long_delay_interval = 5  # 긴 휴식 간격
        # self.long_delay_time = 180  # 긴 휴식 시간
        self.filename = filename

    def _random_delay(self):
        time.sleep(random.uniform(2, 4))

    def _check_session(self):
        self.request_count += 1
        if self.request_count >= self.max_requests_per_session:
            # if self.request_count % (self.max_requests_per_session * self.long_delay_interval) == 0:
            #     print(f"긴 휴식: {self.long_delay_time}초 대기 중...")
            #     time.sleep(self.long_delay_time)
            # else:
            #     print(f"짧은 휴식: {self.session_delay}초 대기 중...")
            #     time.sleep(self.session_delay)
            print(f"휴식: {self.session_delay}초 대기 중...")
            time.sleep(self.session_delay)
            
            self.session = requests.Session()
            self.request_count = 0
            self._random_delay()

    def set_options(self):
        options = Options()
        options.add_argument(f"user-agent={self.ua.random}")
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])  
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('--disable-infobars')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-popup-blocking')
        options.add_argument('--disable-notifications')
        options.add_argument('--headless')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        return options

    def save_to_csv(self, data, headers, mode='a'):        
        try:
            os.makedirs(os.path.dirname(self.filename), exist_ok=True)
            write_header = mode == 'w' or not os.path.exists(self.filename)
            
            with open(self.filename, mode, newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                if write_header:
                    writer.writerow(headers)
                writer.writerows(data)
            
            print(f"데이터가 {self.filename}에 저장되었습니다.")
        except Exception as e:
            print(f"파일 저장 중 오류 발생: {e}")

class LinkCollector(BaseCollector):
    def __init__(self, filename='news/news_links_2023.csv'):
        super().__init__(filename)
        self.temp_links = []
        self.max_workers = 3  # 동시 처리할 날짜 수

    def get_news_links(self, date):
        print(f"< 날짜: {date} 시작 >")
        options = self.set_options()
        try:
            service = Service()
            driver = webdriver.Chrome(service=service, options=options)
        except Exception as e:
            print(f"❌ ChromeDriver 초기화 실패: {e}")
            print("👉 ChromeDriverManager를 통한 재시도")
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
        
        try:
            URL = "https://news.naver.com/breakingnews/section/101/262?date=" + str(date)
            driver.get(URL)
            # self._check_session()  # 봇 차단 방지용 세션 체크
            # self._random_delay()   # 봇 차단 방지용 랜덤 딜레이

            wait = WebDriverWait(driver, 5)
            last_height = driver.execute_script("return document.body.scrollHeight")

            while True:  # 더보기 버튼 찾기
                # 일반 스크롤 사용 (부드러운 스크롤 대신)
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                # self._random_delay()   # 봇 차단 방지용 랜덤 딜레이
                
                # 새로운 높이 계산
                new_height = driver.execute_script("return document.body.scrollHeight")
                
                # 스크롤이 실제로 내려갔는지 확인
                if new_height == last_height:
                    try:
                        more_btn = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "_CONTENT_LIST_LOAD_MORE_BUTTON")))
                        if more_btn.is_displayed():
                            more_btn.click()
                            # print("더보기 버튼 클릭")
                            # self._random_delay()   # 봇 차단 방지용 랜덤 딜레이
                            # self._check_session()  # 봇 차단 방지용 세션 체크
                        else:
                            break
                    except:
                        # print("더보기 버튼 X")
                        break
                
                last_height = new_height
            
            soup = BeautifulSoup(driver.page_source, "html.parser")
            news_links = [(date, a.get("href")) for a in soup.select("a.sa_text_title") if a.get("href")]
            return news_links
            
        finally:
            driver.quit()
            print(f"날짜: {date} 총 링크 개수: {len(news_links)}")

    def add_links(self, new_links):
        self.temp_links.extend(new_links)
        if len(self.temp_links) >= self.save_interval:
            self.save_to_csv(self.temp_links, ['date', 'url'])
            self.temp_links = []

    def collect_links_by_date_range(self, start_date, end_date):
        date_list = []
        current_date = start_date
        while current_date <= end_date:
            date_list.append(current_date.strftime('%Y%m%d'))
            current_date += timedelta(days=1)

        try:
            # 다중 스레드로 링크 수집
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                future_to_date = {executor.submit(self.get_news_links, date): date for date in date_list}
                for future in as_completed(future_to_date):
                    date = future_to_date[future]
                    try:
                        links = future.result()
                        self.add_links(links)
                    except Exception as e:
                        print(f"날짜 {date} 처리 중 오류 발생: {e}")

            # 남은 링크 저장
            if self.temp_links:
                self.save_to_csv(self.temp_links, ['date', 'url'])
                
        except KeyboardInterrupt:
            print("\n프로그램이 중단되었습니다. 현재까지 수집된 데이터를 저장합니다...")
            if self.temp_links:
                self.save_to_csv(self.temp_links, ['date', 'url'])
            print("저장이 완료되었습니다. 프로그램을 종료합니다.")
            exit(0)

# --------------------------------------------------------------------------------------------------------------

class ContentCollector(BaseCollector):
    def __init__(self, input_filename='news/news_links_2023.csv', output_filename='news/news_content_2023.csv'):
        super().__init__(output_filename)
        self.input_filename = input_filename
        self.processed_news = []
        self.max_workers = 5  # 동적 수집 기본값
        self.use_static = False  # 정적/동적 수집 모드 설정

    def set_static_mode(self, use_static=True):
        """정적/동적 수집 모드 설정"""
        self.use_static = use_static
        if use_static:
            self.max_workers = 10  # 정적 수집시 더 많은 워커 사용
        else:
            self.max_workers = 5   # 동적 수집시 기본 워커 수

    def clean_content(self, content):
        if not content:
            print("❌ clean_content: content가 None입니다")
            return None

        print("✅ clean_content: 본문 태그 정리 시작")
        print(content)
        
        try:
            # 기사 내용 요약 제거
            for div in content.find_all('div', style=lambda x: x and 'border:1px solid #ca7f8d' in x):
                div.decompose()
            
            for tag in content.find_all('strong', class_='media_end_summary'):
                tag.decompose()
            for tag in content.find_all('span', class_='end_photo_org'):
                tag.decompose()
            for tag in content.find_all(['table', 'script', 'style', 'aside', 'footer', 'em', 'img']):
                tag.decompose()
            for tag in content.find_all('span', attrs={'data-lang': 'en'}):
                tag.unwrap()

            # br 태그는 명시적으로 줄바꿈으로 대체
            for br in content.find_all('br'):
                br.replace_with('enter')

            # 모든 텍스트 노드를 하나로 붙이고, 중간의 불필요한 \n 제거
            text = content.get_text(separator='', strip=True)
            
            if not text:  # 텍스트가 비어있는 경우
                print("❌ 텍스트 추출 실패: 빈 텍스트")
                return None
            
            # text.re.sub(r'━', 'enter', text)
                
            print(f"✅ 초기 텍스트 추출 성공 (길이: {len(text)}자)")
            text = text.replace('enter', '\n')
            
            # 출처 및 기자 정보 제거
            text = re.sub(r'【[^】]*】', '', text)  # 【】로 둘러싸인 텍스트
            text = re.sub(r'\([^)]*=[^)]*(?:기자|디자이너|특파원)[^)]*\)', '', text)  # (기자=이름) 형식
            text = re.sub(r'\[[^]]*=[^]]*(?:기자|특파원)\]', '', text)  # [기자=이름] 형식
            text = re.sub(r'\[[^\]]*(?:기자|특파원|디자이너)\]', '', text)  # [이름 기자] 형식
            text = re.sub(r'\[[^=]*=[^]]+\]', '', text)  # [이름=값] 형식
            text = re.sub(r'(?:\s|\n)[가-힣]+\s+(?:기자|특파원|디자이너)\s*=\s*', '', text)  # 이름 기자= 형식
            text = re.sub(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', '', text)  # 이메일 주소
            
            # 대괄호로 둘러싸인 언론사 이름과 편집자주 제거 (더 보수적으로 수정)
            text = re.sub(r'^\[[^\]]*(?:뉴스|편집자주)\]', '', text)  # 시작 부분의 [뉴스] 또는 [편집자주]
            text = re.sub(r'^\[[^\]]*\]', '', text)  # 시작 부분의 대괄호로 둘러싸인 텍스트
            text = re.sub(r'\n\[[^\]]*\]', '', text)  # 줄 시작 부분의 대괄호로 둘러싸인 텍스트
            
            # 특수 기호 제거
            text = re.sub(r'[■▲◆●○◎◇□△▽※▶]', '', text)  # 특수 기호 제거
            
            # 연속된 큰따옴표를 하나로 정리
            text = re.sub(r'""+', '"', text)
            
            # 연속된 줄바꿈 처리 및 공백 정리 (마지막에 한 번만 수행)
            text = re.sub(r'\n\s*\n', '\n', text)
            text = re.sub(r' +', ' ', text)  # 연속된 공백 하나로
            
            # 각 줄의 앞뒤 공백 제거
            text = '\n'.join(line.strip() for line in text.splitlines())
            
            if not text:  # 최종 정제 후 텍스트가 비어있는 경우
                print("❌ 텍스트 정제 실패: 최종 텍스트가 비어있음")
                return None
                
            print(f"✅ 최종 텍스트 정제 성공 (길이: {len(text)}자)")
            return text
            
        except Exception as e:
            print(f"❌ 텍스트 정제 중 오류 발생: {str(e)}")
            return None

    def get_news(self, url):
        if self.use_static:
            return self.get_news_static(url)
        else:
            return self.get_news_dynamic(url)

    
    def get_news_static(self, url):  # 정적으로 뉴스 수집
        try:
            # self._random_delay()   # 봇 차단 방지용 랜덤 딜레이
            print(f"🔗 페이지 요청 중: {url}")
            
            headers = {'User-Agent': self.ua.random}
            response = self.session.get(url, headers=headers)
            response.raise_for_status()
            
            # self._check_session()  # 봇 차단 방지용 세션 체크
            # self._random_delay()   # 봇 차단 방지용 랜덤 딜레이

            soup = BeautifulSoup(response.text, "html.parser")

            title = (
                soup.select_one("h2.media_end_head_headline")
                or soup.select_one("h3.media_end_head_headline")
                or soup.select_one("#ct > div.media_end_head.go_trans > div_media_end_head_title > h2")
            )

            if title:
                print(f"✅ 제목 추출 성공: {title.get_text(strip=True)}")
            else:
                print(f"❌ 제목 추출 실패: {url}")

            content = (
                soup.select_one("div#newsct_article")
                or soup.select_one("article#dic_area")
                or soup.select_one("#articeBody")
            )

            if content:
                print("✅ 본문 태그 추출 성공 (clean_content로 전달)")
            else:
                print(f"❌ 본문 태그 추출 실패: {url}")

            content_clean = self.clean_content(content)

            if content_clean:
                print(f"✅ 본문 정제 성공 (글자 수: {len(content_clean)}자)")
            else:
                print(f"❌ 본문 정제 실패: {url}")

            if title and content_clean:
                return {
                    'title': title.get_text(strip=True),
                    'content': content_clean
                }

            print(f"❌ 최종 결과 반환 실패: {url}")
            return None

        except Exception as e:
            print(f"❌ 예외 발생: {url} - {str(e)}")
            return None


    def get_news_dynamic(self, url):  # 동적으로 뉴스 수집
        options = self.set_options()
        try:
            service = Service()
            driver = webdriver.Chrome(service=service, options=options)
        except Exception as e:
            print(f"❌ ChromeDriver 초기화 실패: {e}")
            print("👉 ChromeDriverManager를 통한 재시도")
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)

        try:
            # self._random_delay()   # 봇 차단 방지용 랜덤 딜레이
            print(f"🔗 페이지 요청 중: {url}")
            driver.get(url)
            
            # self._random_delay()   # 봇 차단 방지용 랜덤 딜레이
            # self._check_session()  # 봇 차단 방지용 세션 체크
            # self._random_delay()   # 봇 차단 방지용 랜덤 딜레이

            soup = BeautifulSoup(driver.page_source, "html.parser")

            title = (
                soup.select_one("h2.media_end_head_headline")
                or soup.select_one("h3.media_end_head_headline")
                or soup.select_one("#ct > div.media_end_head.go_trans > div_media_end_head_title > h2")
            )

            if title:
                print(f"✅ 제목 추출 성공: {title.get_text(strip=True)}")
            else:
                print(f"❌ 제목 추출 실패: {url}")

            content = (
                soup.select_one("div#newsct_article")
                or soup.select_one("article#dic_area")
                or soup.select_one("#articeBody")
            )

            if content:
                print("✅ 본문 태그 추출 성공 (clean_content로 전달)")
            else:
                print(f"❌ 본문 태그 추출 실패: {url}")

            content_clean = self.clean_content(content)

            if content_clean:
                print(f"✅ 본문 정제 성공 (글자 수: {len(content_clean)}자)")
            else:
                print(f"❌ 본문 정제 실패: {url}")

            if title and content_clean:
                return {
                    'title': title.get_text(strip=True),
                    'content': content_clean
                }

            print(f"❌ 최종 결과 반환 실패: {url}")
            return None

        except WebDriverException as e:
            print(f"❌ WebDriverException 발생: {url} - {str(e)}")
            return None
        except Exception as e:
            print(f"❌ 예외 발생: {url} - {str(e)}")
            return None
        finally:
            driver.quit()

    def process_single_news(self, row):  # 단일 뉴스 처리
        try:
            date, url = row
            print(f"처리 중: {url}")
            
            news_data = self.get_news(url)
            if news_data and news_data.get('title') and news_data.get('content'):
                print(f"처리 완료: {url}")
                return [date, url, news_data['title'], news_data['content']]
            else:
                print(f"❌ 데이터 추출 실패: {url}")
                return [date, url, '', '']
                
        except Exception as e:
            print(f"❌ URL 처리 중 오류 발생: {str(e)}")
            return [row[0] if len(row) > 0 else '', row[1] if len(row) > 1 else '', '', '']

    def prepare_content_file(self):
        if os.path.exists(self.filename):  # 파일이 있을 때 초기화 X
            print(f"{self.filename} 파일이 이미 존재합니다. 초기화를 건너뜁니다.")
            return False
            
        try:  # 초기화
            print(f"{self.input_filename} 파일을 기반으로 {self.filename} 파일을 초기화합니다.")
            
            # URL 목록 읽기
            with open(self.input_filename, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader)  # 헤더 읽기
                rows = list(reader)
            
            # title, content 빈 문자열로 초기화
            with open(self.filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['date', 'url', 'title', 'content'])  # 헤더 작성
                
                # date와 url만 복사하고 title과 content는 비워둠
                for row in rows:
                    if len(row) >= 2:
                        writer.writerow([row[0], row[1], '', ''])
                    
            print(f"{len(rows)}개의 링크를 {self.filename}에 초기화했습니다.")
            return True
            
        except Exception as e:
            print(f"content 파일 초기화 중 오류 발생: {e}")
            return False

    def process_news_content(self):
        try:
            # 1. content 파일이 없으면 초기화
            self.prepare_content_file()
            
            # 2. content 파일 읽기
            content_data = []
            empty_rows = []
            
            with open(self.filename, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader)  # 헤더 읽기
                
                for i, row in enumerate(reader):
                    content_data.append(row)
                    
                    # title이나 content가 비어있는 행 찾기
                    if len(row) < 4 or not row[2] or not row[3]:
                        empty_rows.append((i, row[:2]))  # (인덱스, [date, url])
            
            if not empty_rows:
                print("처리할 빈 내용이 없습니다. 모든 뉴스가 이미 수집되었습니다.")
                return
                
            print(f"총 {len(content_data)}개 중 {len(empty_rows)}개의 빈 내용이 있습니다.")
            
            # 3. 빈 내용이 있는 URL만 처리
            processed = 0
            total = len(empty_rows)
            
            # 다중 스레드로 처리
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                future_to_idx = {executor.submit(self.process_single_news, row[1]): row[0] for row in empty_rows}
                
                for future in as_completed(future_to_idx):
                    idx = future_to_idx[future]
                    try:
                        result = future.result()
                        processed += 1
                        
                        if result and len(result) >= 4 and result[2] and result[3]:
                            # 원본 데이터의 해당 행 업데이트
                            content_data[idx] = result
                            print(f"✅ [{processed}/{total}] 처리 성공: {result[1]}")
                        else:
                            print(f"❌ [{processed}/{total}] 처리 실패: {empty_rows[future_to_idx[future]][1][1]}")
                        
                        # 중간 저장 (매 10개 처리 후)
                        if processed % self.save_interval == 0:
                            self.save_to_csv(content_data, headers, mode='w')
                            print(f"📝 중간 저장 완료: {processed}/{total}")
                            
                    except Exception as e:
                        print(f"❌ URL 처리 중 오류 발생: {e}")
                        processed += 1
            
            # 최종 저장
            self.save_to_csv(content_data, headers, mode='w')
            print(f"📝 최종 저장 완료: 총 {processed}/{total} 처리됨")
            
        except Exception as e:
            print(f"❌ 본문 처리 중 오류 발생: {e}")

if __name__ == "__main__":
    # 링크 수집
    # link_collector = LinkCollector('data/global_economy/raw_news/news_links_2022.csv')
    # start_date = datetime(2022, 1, 1)
    # end_date = datetime(2022, 12, 31)
    # link_collector.collect_links_by_date_range(start_date, end_date)
    
    # ⭐ 기간 설정 완료
    
    # 본문 수집 (정적/동적 모드 선택 가능)
    # for month in range(1, 7):  # 7월부터 12월까지
    #     print(f"\n{'='*50}")
    #     print(f"📅 {month}월 데이터 수집 시작")
    #     print(f"{'='*50}\n")
        
    #     content_collector = ContentCollector(
    #         input_filename=f'data/global_economy/raw_news/2024/news_content_2024-{month:02d}.csv',
    #         output_filename=f'data/global_economy/raw_news/2024/news_content_2024-{month:02d}.csv'
    #     )
        
    #     # 정적 모드로 설정 (기본값은 동적 모드)
    #     content_collector.set_static_mode(True)
        
    #     content_collector.process_news_content()
        
    #     print(f"\n{'='*50}")
    #     print(f"✅ {month}월 데이터 수집 완료")
    #     print(f"{'='*50}\n")

    
    # content_collector = ContentCollector(
    #     input_filename='data/keyword_news/XLF/XLF_links_2024.csv',
    #     output_filename='data/keyword_news/XLF/XLF_content_2024.csv'
    # )

    # content_collector.set_static_mode(True)
    # content_collector.process_news_content()

    # test
    pass