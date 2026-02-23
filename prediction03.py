import pandas as pd

path = 'data/cloudtrail_logs_train.parquet'
# path = 'data/cloudtrail_logs_test.parquet'
# path = 'data/cloudtrail_logs_merged.parquet'

with open(path, 'rb') as f:
    head = f.read(4)
    f.seek(-4, 2)  # 파일 끝에서 4바이트
    tail = f.read(4)

print("HEAD:", head, "TAIL:", tail)  # 둘 다 b'PAR1'이어야 함

# # 데이터 로드
test_data  = pd.read_parquet('data/cloudtrail_logs_train.parquet')
# train_data = pd.read_parquet('data/cloudtrail_logs_train.parquet')

print("✅ Test shape:", test_data.shape)
# print("✅ Train shape:", train_data.shape)

# # 레이블 컬럼 이름 정의
label_column = 'class'