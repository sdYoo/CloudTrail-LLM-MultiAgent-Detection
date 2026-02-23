# CloudTrail-LLM-MultiAgent-Detection

AWS CloudTrail 로그 기반 이상탐지 및 LLM 멀티에이전트 분석 프로젝트입니다.

## 환경 설정

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 데이터 경로

- `data/cloudtrail_logs_merged.parquet` - 원본 CloudTrail 로그 (병합본)
- `data/cloudtrail_logs_train.parquet` - 학습용 (8:2 분할)
- `data/cloudtrail_logs_test.parquet` - 검증용
- `data/cloudtrail_anomaly_features.parquet` - 이상탐지용 파생변수 (노트북 실행 후 생성)
- `data/cloudtrail_labeled.csv` - prediction01용 라벨 데이터 (필요 시 배치)

## 실행 순서

1. `data/cloudtrail_logs_merged.parquet` 준비 후 프로젝트 루트에서 실행
2. **데이터 분할**: `python splitData.py` (merged → train/test)
3. **탐색/전처리**: `anomaly_test_01/cloudtrail_anomaly_analysis.ipynb`
4. **모델 학습/평가**: `python prediction01.py`, `python prediction02.py`

## 주의사항

- 데이터 파일(`*.parquet`)은 `.gitignore`로 제외됩니다. 로컬에서 준비 후 `data/` 폴더에 배치하세요.
- 스크립트·노트북은 **프로젝트 루트**를 작업 디렉터리로 실행하세요.
