from sentence_transformers import SentenceTransformer
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime
import glob
import os
import logging

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class NewsEmbedder:
    """
    뉴스 텍스트를 임베딩 벡터로 변환하는 클래스입니다.
    SentenceTransformer를 사용하여 다국어 텍스트를 임베딩합니다.
    """
    
    def __init__(self, model_name: str = 'paraphrase-multilingual-MiniLM-L12-v2'):
        """
        Args:
            model_name (str): 사용할 SentenceTransformer 모델의 이름
        """
        try:
            self.model = SentenceTransformer(model_name)
            self.date_embeddings: Dict[str, np.ndarray] = {}
            self.embedding_dim = self.model.get_sentence_embedding_dimension()
            logger.info(f"Initialized NewsEmbedder with model: {model_name}")
            logger.info(f"Embedding dimension: {self.embedding_dim}")
        except Exception as e:
            logger.error(f"Error initializing NewsEmbedder: {str(e)}")
            raise
        
    def fit(self, df: pd.DataFrame) -> None:
        """
        DataFrame에서 뉴스 데이터를 읽어 날짜별로 임베딩 벡터를 생성합니다.
        
        Args:
            df (pd.DataFrame): date, url, title, content 컬럼을 포함한 DataFrame
        """
        logger.info('Starting news embeddings generation...')

        try:
            df = df[['date', 'content']]
            
            # 날짜별로 그룹화
            grouped = df.groupby('date')
            logger.info(f"Processing {len(grouped)} unique dates")
            
            # 각 날짜별로 임베딩 생성
            for date, data in grouped:
                texts = data['content'].tolist()
                logger.debug(f"Processing {len(texts)} texts for date {date}")
                
                # 임베딩
                embeddings = self.model.encode(texts, show_progress_bar=True)
                
                # 단순 평균 임베딩
                # [TODO] Weighted Mean Pooling 적용
                avg_embedding = np.mean(embeddings, axis=0)
                
                # 날짜별 임베딩 저장
                self.date_embeddings[date] = avg_embedding
                logger.debug(f"Generated embedding for date {date}")

        except Exception as e:
            logger.error(f"Error in fit method: {str(e)}")
            raise
    
    def get_embeddings(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> Dict[str, np.ndarray]:
        """
        특정 기간의 임베딩 벡터들을 반환합니다.
        
        Args:
            start_date (datetime, optional): 시작 날짜
            end_date (datetime, optional): 종료 날짜
            
        Returns:
            Dict[str, np.ndarray]: 날짜별 임베딩 벡터 딕셔너리
        """
        if start_date is None and end_date is None:
            logger.debug("Returning all embeddings")
            return self.date_embeddings
            
        filtered_embeddings = {}
        for date, embedding in self.date_embeddings.items():
            if start_date and date < start_date:
                continue
            if end_date and date > end_date:
                continue
            filtered_embeddings[date] = embedding
        
        logger.info(f"Returning {len(filtered_embeddings)} embeddings for the specified date range")
        return filtered_embeddings
    
    def get_embedding_dimension(self) -> int:
        """
        임베딩 벡터의 차원 수를 반환합니다.
        
        Returns:
            int: 임베딩 벡터의 차원 수
        """
        return self.embedding_dim

    def save_embeddings(self, path: str) -> None:
        """
        임베딩 벡터를 파일로 저장합니다.
        
        Args:
            path (str): 저장할 파일 경로
        """
        try:
            np.save(path, self.date_embeddings)
            logger.info(f"Successfully saved embeddings to {path}")
        except Exception as e:
            logger.error(f"Error saving embeddings: {str(e)}")
            raise

    def load_embeddings(self, path: str) -> None:
        """
        저장된 임베딩 벡터를 파일에서 로드합니다.
        
        Args:
            path (str): 로드할 파일 경로
        """
        try:
            self.date_embeddings = np.load(path, allow_pickle=True).item()
            logger.info(f"Successfully loaded embeddings from {path}")
        except Exception as e:
            logger.error(f"Error loading embeddings: {str(e)}")
            raise

if __name__ == "__main__":
    # 월별 뉴스 파일 경로 패턴
    file_pattern = 'data/global_economy/raw_news/2023/news_content_2023-*.csv'
    file_list = sorted(glob.glob(file_pattern))
    logger.info(f"Found {len(file_list)} files to process")

    for file_path in file_list:
        logger.info(f"Processing {file_path}")
        try:
            df = pd.read_csv(file_path)
            embedder = NewsEmbedder()
            embedder.fit(df)
            
            # 파일명에서 월 추출
            base_name = os.path.basename(file_path)
            month = base_name.replace('news_content_', '').replace('.csv', '')
            save_path = f'data/global_economy/embedded_news/2023/news_embeddings_{month}.npy'
            
            # 저장 디렉토리가 없으면 생성
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            
            embedder.save_embeddings(save_path)
            logger.info(f"Completed processing {file_path}")
            
        except Exception as e:
            logger.error(f"Error processing {file_path}: {str(e)}")
            continue