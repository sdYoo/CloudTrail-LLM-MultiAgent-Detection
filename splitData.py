import pandas as pd
import pyarrow.parquet as pq
import numpy as np
import os

# Parquet 파일 경로 (상대 경로)
input_file = "data/cloudtrail_logs_merged.parquet"

# 출력 디렉토리
output_dir = "data"
os.makedirs(output_dir, exist_ok=True)

print("📖 Parquet 파일 읽는 중...")
df = pd.read_parquet(input_file)

print(f"✅ 전체 데이터: {len(df):,} 행")

# 랜덤 셔플 (재현성을 위해 시드 설정)
np.random.seed(42)
df_shuffled = df.sample(frac=1).reset_index(drop=True)

# 8:2로 분리
split_idx = int(len(df_shuffled) * 0.8)
train_df = df_shuffled[:split_idx]
test_df = df_shuffled[split_idx:]

print(f"✅ Training 데이터: {len(train_df):,} 행 ({len(train_df)/len(df)*100:.1f}%)")
print(f"✅ Test 데이터: {len(test_df):,} 행 ({len(test_df)/len(df)*100:.1f}%)")

# 저장
train_output = os.path.join(output_dir, "cloudtrail_logs_train.parquet")
test_output = os.path.join(output_dir, "cloudtrail_logs_test.parquet")

train_df.to_parquet(train_output, index=False)
test_df.to_parquet(test_output, index=False)

print("\n✅ 완료!")