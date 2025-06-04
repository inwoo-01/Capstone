import pandas as pd

df = pd.read_csv('data/keyword_news/XLF/archive/XLF_links_2024.csv')
print("원본 컬럼:", df.columns.tolist())

# 첫 번째 행 삭제
df = df[['date', 'url']]

print("변경 후 컬럼:", df.columns.tolist())
df.to_csv('data/keyword_news/XLF/XLF_links_2024.csv', index=False)