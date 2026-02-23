# !pip -q install autogluon scikit-learn pandas numpy

import pandas as pd
import numpy as np
from autogluon.tabular import TabularPredictor
from sklearn.model_selection import train_test_split
from sklearn.ensemble import IsolationForest

# ============= 0) 데이터 준비 =============
# df = pd.read_parquet('cloudtrail_logs_merged.parquet')  # 또는 CSV
# 여기서는 df가 이미 메모리에 있다고 가정
# df = ...  # 주신 데이터프레임

# 안전한 결측 처리 (문자형 None/NaN 정리)

df = pd.read_parquet('data/cloudtrail_logs_train.parquet')

df = df.copy()
for c in df.columns:
    if df[c].dtype == 'object':
        df[c] = df[c].replace({'None': np.nan, 'null': np.nan})

# eventTime 파싱
if 'eventTime' in df.columns:
    df['eventTime'] = pd.to_datetime(df['eventTime'], errors='coerce', utc=True)

# ============= 1) 간단한 피처 엔지니어링 =============
def ip_to_prefix(ip):
    # 너무 고유한 IP는 일반화: 앞 두 옥텟만 남겨 카디널리티 축소
    if pd.isna(ip): 
        return np.nan
    parts = str(ip).split('.')
    return '.'.join(parts[:2]) if len(parts) == 4 else ip

fe = df.copy()

# 시간 파생
if 'eventTime' in fe.columns:
    fe['hour']      = fe['eventTime'].dt.hour
    fe['dow']       = fe['eventTime'].dt.dayofweek  # 0=월
    fe['is_weekend']= fe['dow'].isin([5,6]).astype(int)

# 에러 플래그
fe['has_error'] = (~fe.get('errorCode', pd.Series(index=fe.index)).isna()).astype(int)

# 사용자/세션 관련 간단 파생
fe['is_root']       = (fe.get('userIdentity.type', '') == 'Root').astype(int)
fe['has_access_key']= (~fe.get('userIdentity.accessKeyId', pd.Series(index=fe.index)).isna()).astype(int)

# userAgent 키워드 플래그(간소화)
ua = fe.get('userAgent', pd.Series(index=fe.index)).fillna('')
fe['ua_console'] = ua.str.contains('console', case=False, na=False).astype(int)
fe['ua_boto3']   = ua.str.contains('boto3',   case=False, na=False).astype(int)

# IP 범용화
fe['ip_prefix'] = fe.get('sourceIPAddress', pd.Series(index=fe.index)).map(ip_to_prefix)

# 최소 유용 컬럼 서브셋(문자+숫자 혼합, AutoGluon이 인코딩 처리)
use_cols = [
    'eventTime', 'eventName', 'eventSource', 'awsRegion', 'ip_prefix', 'userAgent',
    'userIdentity.type', 'userIdentity.accessKeyId', 'recipientAccountId',
    'hour', 'dow', 'is_weekend', 'has_error', 'is_root', 'has_access_key', 'ua_console', 'ua_boto3'
]
use_cols = [c for c in use_cols if c in fe.columns]
data = fe[use_cols].copy()

# ============= 2) (옵션) 비지도: IsolationForest로 의사라벨 생성 =============
# 이미 라벨이 있다면 이 블록을 건너뛰고 label='is_anomaly' 로 바로 학습
LABEL = 'is_anomaly'
if LABEL not in data.columns:
    work = data.copy()

    # 간단 인코딩: 오브젝트는 카테고리 코드로(고도화는 AutoGluon이 알아서 처리하지만,
    # IsolationForest는 숫자만 받으니 약식 전처리)
    for c in work.columns:
        if work[c].dtype == 'object':
            work[c] = work[c].astype('category').cat.codes
    # eventTime도 숫자로 변환(Unix time)
    if 'eventTime' in work.columns:
        work['eventTime'] = pd.to_datetime(work['eventTime'], errors='coerce', utc=True).astype('int64') // 10**9

    work = work.fillna(-1)

    iso = IsolationForest(n_estimators=300, contamination=0.01, random_state=42)
    iso_labels = iso.fit_predict(work.values)  # 1(정상), -1(이상)
    data[LABEL] = (iso_labels == -1).astype(int)

# ============= 3) 학습/검증 분할(시간 기준 권장) =============
if 'eventTime' in data.columns:
    t = pd.to_datetime(data['eventTime'], errors='coerce', utc=True)
    t_cut = t.quantile(0.8)
    train_df = data[t <= t_cut].copy()
    test_df  = data[t >  t_cut].copy()
else:
    train_df, test_df = train_test_split(data, test_size=0.2, stratify=data[LABEL], random_state=42)

print("Train/Test shapes:", train_df.shape, test_df.shape)
print("Class ratio (train):", train_df[LABEL].mean(), " (test):", test_df[LABEL].mean())

# ============= 4) 클래스 불균형 가중치 =============
pos_rate = train_df[LABEL].mean() + 1e-9
w_pos = 0.5 / pos_rate
w_neg = 0.5 / (1 - pos_rate)
train_df['weight'] = np.where(train_df[LABEL] == 1, w_pos, w_neg)

# ============= 5) AutoGluon 학습 =============
predictor = TabularPredictor(
    label=LABEL,
    problem_type='binary',
    eval_metric='f1',
).fit(
    train_data=train_df,
    sample_weight='weight',
    presets='best_quality',   # 시간이 급하면 'medium_quality_faster_train'
    time_limit=None,
    hyperparameters={
        'GBM': {}, 'CAT': {}, 'XGB': {}, 'NN_TORCH': {}, 'RF': {}, 'XT': {}
    }
)

# ============= 6) 평가 =============
from sklearn.metrics import precision_recall_curve, f1_score, roc_auc_score, classification_report

proba = predictor.predict_proba(test_df)
y_true = test_df[LABEL].values

prec, rec, thr = precision_recall_curve(y_true, proba)
f1s = 2*prec*rec / (prec + rec + 1e-12)
best_idx = f1s.argmax()
best_thr = thr[max(best_idx-1, 0)] if len(thr) > 0 else 0.5

y_pred = (proba >= best_thr).astype(int)

print(f"[Best threshold by F1] {best_thr:.4f}")
print(f"F1  : {f1_score(y_true, y_pred):.4f}")
try:
    print(f"AUC : {roc_auc_score(y_true, proba):.4f}")
except:
    pass
print(classification_report(y_true, y_pred, digits=4))

# 중요도 상위 피처
imp = predictor.feature_importance(test_df)
print("\n[Top features]\n", imp.head(20))