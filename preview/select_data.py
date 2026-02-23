"""
CloudTrail 로그 Parquet 파일 조회 스크립트
cloudtrail_logs 폴더의 parquet 파일을 읽고 조회하는 기능 제공
"""

import os
import pandas as pd
import pyarrow.parquet as pq
from pathlib import Path


def list_parquet_files(data_dir: str = "../cloudtrail_logs") -> list:
    """
    cloudtrail_logs 폴더의 parquet 파일 목록을 반환
    
    Args:
        data_dir: parquet 파일이 있는 디렉토리 경로
        
    Returns:
        parquet 파일 경로 리스트
    """
    data_path = Path(__file__).parent / data_dir
    parquet_files = list(data_path.glob("*.parquet"))
    return sorted(parquet_files)


def read_parquet(file_path: str) -> pd.DataFrame:
    """
    Parquet 파일을 읽어서 DataFrame으로 반환
    
    Args:
        file_path: parquet 파일 경로
        
    Returns:
        pandas DataFrame
    """
    print(f"📥 Loading: {file_path}")
    table = pq.read_table(file_path)
    df = table.to_pandas()
    return df


def show_data_info(df: pd.DataFrame, file_name: str = ""):
    """
    DataFrame의 기본 정보를 출력
    
    Args:
        df: pandas DataFrame
        file_name: 파일 이름 (출력용)
    """
    print(f"\n{'='*60}")
    if file_name:
        print(f"📊 파일: {file_name}")
    print(f"{'='*60}")
    print(f"행 수: {len(df):,}")
    print(f"열 수: {len(df.columns)}")
    print(f"\n컬럼 목록:")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i:2d}. {col}")
    print(f"\n데이터 타입:")
    print(df.dtypes)
    print(f"\n기본 통계:")
    print(df.describe(include='all'))
    print(f"\n결측값:")
    print(df.isnull().sum())


def preview_data(df: pd.DataFrame, n_rows: int = 5):
    """
    DataFrame의 처음 n_rows 행을 출력
    
    Args:
        df: pandas DataFrame
        n_rows: 출력할 행 수
    """
    print(f"\n{'='*60}")
    print(f"📋 처음 {n_rows}행 미리보기:")
    print(f"{'='*60}")
    print(df.head(n_rows).to_string())


def main():
    """메인 함수: parquet 파일 목록을 보여주고 선택하여 조회"""
    # Parquet 파일 목록 가져오기
    parquet_files = list_parquet_files()
    
    if not parquet_files:
        print("❌ cloudtrail_logs 폴더에 parquet 파일이 없습니다.")
        return
    
    print("📁 발견된 Parquet 파일:")
    for i, file_path in enumerate(parquet_files, 1):
        file_size = file_path.stat().st_size / (1024 * 1024)  # MB
        print(f"  {i}. {file_path.name} ({file_size:.2f} MB)")
    
    # 모든 파일 조회
    print(f"\n{'='*60}")
    print("모든 파일 조회 중...")
    print(f"{'='*60}")
    
    for file_path in parquet_files:
        try:
            df = read_parquet(str(file_path))
            show_data_info(df, file_path.name)
            preview_data(df, n_rows=3)
            print("\n")
        except Exception as e:
            print(f"❌ 오류 발생 ({file_path.name}): {e}\n")


if __name__ == "__main__":
    main()