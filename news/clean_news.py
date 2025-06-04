import re
import pandas as pd

def remove_korean_in_parentheses(text):
    # 괄호 안에 한글이 있으면 제거
    return re.sub(r'\([가-힣\s\d\W]*\)', '', text)

def is_korean(text):
    return bool(re.search(r'[가-힣]', text))

def is_english(text):
    # 영어 알파벳이 일정 개수 이상 포함된 줄
    return len(re.findall(r'[A-Za-z]', text)) > 10  # 임계값은 데이터에 따라 조정

def remove_city_prefix(line):
    # 예: SEOUL --, NEW YORK -- 등으로 시작하는 줄 제거
    return re.sub(r"^[A-Z][A-Za-z\s\.\-\']+--\s*", '', line)

def is_separator(line):
    # 구분선(Separator)인지 확인: -만 5개 이상 반복된 줄
    return re.fullmatch(r'-{5,}', line.strip()) is not None

def clean_content(content):
    if pd.isna(content) or content == "" or content is None:
        return content
        
    try:
        content = str(content).strip()
        if not content:
            return ""
            
        # 특수기호 제거
        content = re.sub(r'[■▲◆●○◎◇□△▽※▶]', '', content)
        lines = content.split('\n')

        # "발로 뛰는 더팩트" 이후 모두 삭제
        cleaned_lines = []
        for line in lines:
            if "발로 뛰는 더팩트" in line:
                break
            cleaned_lines.append(line)

        # separator 줄은 미리 제거
        cleaned_lines = [line for line in cleaned_lines if not is_separator(line)]
        # city prefix 제거
        cleaned_lines = [remove_city_prefix(line) for line in cleaned_lines]
        eng_lines = [line for line in cleaned_lines if is_english(line) and not is_korean(line)]
        if len(eng_lines) >= 3:
            # 영어 줄이 3줄 이상이면, 한글 포함 줄은 모두 삭제
            return '\n'.join(eng_lines)
        else:
            return '\n'.join([line for line in cleaned_lines if not is_separator(line)])
    except Exception as e:
        print(f"Error processing content: {str(e)}")
        return content

if __name__ == "__main__":
    year = '2024'
    keyword = 'XLF'

    # 2022년 1월부터 12월까지의 데이터 처리
    for month in range(1, 13):
        # 월을 두 자리 숫자로 포맷팅
        month_str = f"{month:02d}"
        file_name = f'data/keyword_news/{keyword}/raw_news/{year}/news_content_{year}-{month_str}.csv'
        
        try:
            df = pd.read_csv(file_name)
            # 타이틀에서 괄호 안 한글 제거 (NaN이 아닌 경우만)
            df['title'] = df['title'].apply(lambda x: remove_korean_in_parentheses(x) if pd.notna(x) else x)
            # content 정제 (NaN이 아닌 경우만)
            df['content'] = df['content'].apply(lambda x: clean_content(x) if pd.notna(x) else x)
            
            df.to_csv(file_name, index=False)
            print(f"{month}월 데이터 처리 완료")
        except FileNotFoundError:
            print(f"{month}월 데이터 파일이 존재하지 않습니다.")
        except Exception as e:
            print(f"{month}월 데이터 처리 중 오류 발생: {str(e)}")