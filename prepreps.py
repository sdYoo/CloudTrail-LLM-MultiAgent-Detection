# import pandas as pd
# import pyarrow.parquet as pq

# # Parquet 파일 경로
# file_path = "data/cloudtrail_logs_merged.parquet"
# pq_file = pq.ParquetFile(file_path)

# # 1) 컬럼 리스트
# print("컬럼 목록:", pq_file.schema.names)

# # 2) 샘플 데이터 5행만
# df = pq_file.read_row_group(0).to_pandas().head(5)

# pd.set_option('display.max_columns', None)
# print(df)

# # 전체 행 수 계산
# total_rows = pq_file.metadata.num_rows
# print(f"✅ 전체 행(Row) 수: {total_rows:,}")

# # 상위 10개 행 출력
# print(df.head(100))


import pandas as pd
import pyarrow.parquet as pq

# Parquet 파일 경로
file_path = "data/cloudtrail_logs_merged.parquet"
pq_file = pq.ParquetFile(file_path)

# 1) 컬럼 리스트
columns = pq_file.schema.names
print("컬럼 목록:", columns)

# ✅ 컬럼명을 텍스트 파일로 저장
with open("columns_list.txt", "w", encoding="utf-8") as f:
    for col in columns:
        f.write(col + "\n")

print("✅ 컬럼 목록이 columns_list.txt 파일로 저장되었습니다.")

# 2) 샘플 데이터 5행만
df = pq_file.read_row_group(0).to_pandas().head(5)

pd.set_option('display.max_columns', None)
print(df)

# 전체 행 수 계산
total_rows = pq_file.metadata.num_rows
print(f"✅ 전체 행(Row) 수: {total_rows:,}")

# 상위 10개 행 출력
print(df.head(10))