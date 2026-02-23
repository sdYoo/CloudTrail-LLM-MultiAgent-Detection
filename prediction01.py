# Colab이라면 설치
# !pip -q install -U pip
# !pip -q install autogluon

from autogluon.tabular import TabularDataset, TabularPredictor
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split

# 0) 데이터 로드
# CSV든 Parquet든 OK (Parquet이면 pd.read_parquet)
df = pd.read_csv('data/cloudtrail_labeled.csv')  # 상대 경로 (data/ 폴더에 파일 배치)
label = 'is_anomaly'  # 0/1

# (선택) 시간 기반 분할 권장: 마지막 20%를 검증으로
# 예: df['eventTime']가 ISO 문자열이면 to_datetime 후 분할
if 'eventTime' in df.columns:
    df['eventTime'] = pd.to_datetime(df['eventTime'], errors='coerce', utc=True)
    cut = df['eventTime'].quantile(0.8)
    train_df = df[df['eventTime'] <= cut].copy()
    test_df  = df[df['eventTime'] >  cut].copy()
else:
    # 시간칼럼이 없으면 계층적 랜덤 분할
    train_df, test_df = train_test_split(df, test_size=0.2, stratify=df[label], random_state=42)

print(train_df.shape, test_df.shape, train_df[label].mean(), test_df[label].mean())

# 1) 클래스 불균형 대응: 샘플 가중치 생성 (가벼운 방식)
pos_rate = train_df[label].mean()
w_pos = 0.5 / (pos_rate + 1e-9)
w_neg = 0.5 / (1 - pos_rate + 1e-9)
train_df['weight'] = np.where(train_df[label] == 1, w_pos, w_neg)

# 2) 학습
predictor = TabularPredictor(
    label=label,
    problem_type='binary',
    eval_metric='f1',    # 불균형에서 유용
).fit(
    train_data=train_df,
    presets='best_quality',     # 품질 우선(시간/리소스 여유 시)
    time_limit=None,            # 시간 제한 설정 가능(초)
    sample_weight='weight',     # 가중치 컬럼 적용
    hyperparameters={
        # 다양한 모델 동시 사용: GBDT/캣/XGB/신경망/랜포
        'GBM': {},
        'CAT': {},
        'XGB': {},
        'NN_TORCH': {},   # 탭형 신경망
        'RF': {},
        'XT': {},         # ExtraTrees
    },
)

# 3) 검증 및 지표
from sklearn.metrics import precision_recall_curve, f1_score, roc_auc_score, classification_report

proba = predictor.predict_proba(test_df)  # 양성(1) 확률
y_true = test_df[label].values

# F1 최적화 임계값 찾기
prec, rec, thr = precision_recall_curve(y_true, proba)
f1s = 2*prec*rec / (prec+rec + 1e-12)
best_idx = f1s.argmax()
best_thr = thr[max(best_idx-1, 0)] if len(thr) > 0 else 0.5

y_pred = (proba >= best_thr).astype(int)

print(f"Best F1 threshold: {best_thr:.4f}")
print(f"F1:  {f1_score(y_true, y_pred):.4f}")
try:
    print(f"AUC: {roc_auc_score(y_true, proba):.4f}")
except:
    pass
print(classification_report(y_true, y_pred, digits=4))

# 상위 중요 피처
imp = predictor.feature_importance(test_df)
print(imp.head(20))
