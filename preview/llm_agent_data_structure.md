# LLM Agent Input/Output 데이터 구조 정리

## 📋 개요
06번 파일(`06.anomaly_detect_application_timewindow (1).ipynb`)의 LLM 멀티 에이전트 시스템에서 사용되는 입력/출력 데이터 구조를 정리한 문서입니다.

---

## 🔵 1. LLM Agent Input Data (입력 데이터)

### 1.1 AnalyzerAgent 입력 데이터 구조

**생성 위치**: Cell 4 (`llm_input_data`)

**데이터 형식**: JSON 배열 (각 요소는 하나의 이상 로그)

```json
{
  "log_id": "LOG_001",
  "ml_detection_result": {
    "anomaly_score": 0.960
  },
  "raw_log_context": {
    "eventName": "DescribeVpcs",
    "sourceIPAddress": "235.129.111.105",
    "userAgent": "Unknown",
    "eventTime": "2020-09-28 02:56:14+00:00",
    "awsRegion": "sa-east-1",
    "errorCode": "",
    "errorMessage": "",
    "userIdentity": {
      "type": "IAMUser",
      "arn": "arn:aws:iam::811596193553:user/backup"
    },
    "consecutive_count": 112,
    "window_pattern_count": 101,
    "rolling_10min_count": 112,
    "time_diff_seconds": 1.0,
    "call_rate_per_second": 1.0,
    "is_time_window_anomaly": 1
  }
}
```

### 1.2 입력 데이터 필드 상세 설명

#### 최상위 필드
| 필드명 | 타입 | 설명 | 예시 |
|--------|------|------|------|
| `log_id` | string | 로그 고유 식별자 | `"LOG_001"` |
| `ml_detection_result` | object | 1차 ML 모델 탐지 결과 | - |
| `raw_log_context` | object | 원본 CloudTrail 로그 컨텍스트 | - |

#### ml_detection_result 객체
| 필드명 | 타입 | 설명 | 범위 |
|--------|------|------|------|
| `anomaly_score` | float | ML 모델이 계산한 이상 점수 | 0.0 ~ 1.0 |

#### raw_log_context 객체 - 기본 이벤트 정보
| 필드명 | 타입 | 설명 | 예시 |
|--------|------|------|------|
| `eventName` | string | AWS API 호출 이름 | `"DescribeVpcs"` |
| `eventSource` | string | AWS 서비스 이름 | `"ec2.amazonaws.com"` |
| `eventTime` | string | 이벤트 발생 시간 (ISO 형식) | `"2020-09-28 02:56:14+00:00"` |
| `awsRegion` | string | AWS 리전 | `"sa-east-1"` |

#### raw_log_context 객체 - 네트워크 정보
| 필드명 | 타입 | 설명 | 예시 |
|--------|------|------|------|
| `sourceIPAddress` | string | 요청 소스 IP 주소 | `"235.129.111.105"` |
| `userAgent` | string | 클라이언트 User Agent | `"Unknown"` 또는 실제 값 |

#### raw_log_context 객체 - 사용자 정보
| 필드명 | 타입 | 설명 | 예시 |
|--------|------|------|------|
| `userIdentity.type` | string | 사용자 타입 | `"IAMUser"`, `"AssumedRole"` 등 |
| `userIdentity.arn` | string | 사용자 ARN | `"arn:aws:iam::811596193553:user/backup"` |

#### raw_log_context 객체 - 오류 정보
| 필드명 | 타입 | 설명 | 예시 |
|--------|------|------|------|
| `errorCode` | string | 에러 코드 (없으면 빈 문자열) | `""` 또는 `"AccessDenied"` |
| `errorMessage` | string | 에러 메시지 (없으면 빈 문자열) | `""` 또는 실제 메시지 |

#### raw_log_context 객체 - 타임윈도우 패턴 분석 (핵심 추가 필드)
| 필드명 | 타입 | 설명 | 예시 |
|--------|------|------|------|
| `consecutive_count` | int | 연속 호출 횟수 | `112` |
| `window_pattern_count` | int | 5분 윈도우 내 패턴 호출 횟수 | `101` |
| `rolling_10min_count` | int | 패턴별 총 호출 수 (10분 롤링) | `112` |
| `time_diff_seconds` | float | 이전 호출과의 시간 간격 (초) | `1.0` |
| `call_rate_per_second` | float | 호출 속도 (회/초) | `1.0` |
| `is_time_window_anomaly` | int | 타임윈도우 이상 여부 (0 또는 1) | `1` |

### 1.3 입력 데이터 생성 프로세스

1. **1차 ML 탐지** (Cell 2)
   - XGBoost 모델로 이상 탐지
   - `anomaly_prediction == 1`인 로그만 필터링

2. **데이터 변환** (Cell 4)
   - 이상 탐지된 로그를 LLM 입력 형식으로 변환
   - 타임윈도우 파생변수 포함
   - JSON 파일로 저장: `/home/sagemaker-user/shared/llm-results/llm_input_data.json`

3. **필터링** (Cell 6, 선택적)
   - 특정 조건으로 추가 필터링 가능
   - 예: `window_pattern_count > 100`인 데이터만 선택

---

## 🟢 2. LLM Agent Output Data (출력 데이터)

### 2.1 AnalyzerAgent 출력 데이터 구조

**메서드**: `AnalyzerAgent.check_false_positive()`

**반환 형식**: Dictionary

```json
{
  "is_false_positive": false,
  "confidence_score": 0.85,
  "analysis_report": "이 이벤트는 의심스러운 활동으로 판단됩니다. 주요 근거는 다음과 같습니다:\n\n1. 비정상적인 API 호출 패턴: DescribeVpcs API를 101회 연속 호출하는 것은 일반적인 운영 활동으로 보기 어렵습니다.\n\n2. 높은 호출 빈도: 1초당 1회의 일정한 속도로 API를 호출하는 패턴은 자동화된 스크립트나 도구를 사용한 것으로 추정됩니다.\n\n..."
}
```

#### AnalyzerAgent 출력 필드 상세
| 필드명 | 타입 | 설명 | 가능한 값 |
|--------|------|------|-----------|
| `is_false_positive` | boolean | 오탐 여부 판정 | `true` (정상), `false` (위협) |
| `confidence_score` | float | 분석 신뢰도 점수 | 0.0 ~ 1.0 |
| `analysis_report` | string | 상세 분석 리포트 (한국어) | 분석 내용 텍스트 |

### 2.2 DecisionAgent 출력 데이터 구조

**메서드**: `DecisionAgent.decide()`

**입력**: 
- `ml_result`: ML 탐지 결과 (anomaly_score 포함)
- `analysis_result`: AnalyzerAgent 출력
- `threat_info`: (선택적) 위협 인텔 정보

**반환 형식**: Dictionary

```json
{
  "risk_level": "Block",
  "reason": "높은 위험 점수에 따라 차단(Block)으로 분류됨.",
  "anomaly_score": 0.960,
  "analysis_confidence": 0.85,
  "threat_score": 0.0,
  "is_false_positive": false,
  "decided_at": "2025-12-07T03:52:24.123456Z"
}
```

#### DecisionAgent 출력 필드 상세
| 필드명 | 타입 | 설명 | 가능한 값 |
|--------|------|------|-----------|
| `risk_level` | string | 위험 수준 | `"Monitor"`, `"Alert"`, `"Block"`, `"Isolate"` |
| `reason` | string | 위험 수준 결정 이유 | 설명 텍스트 |
| `anomaly_score` | float | ML 이상 점수 | 0.0 ~ 1.0 |
| `analysis_confidence` | float | LLM 분석 신뢰도 | 0.0 ~ 1.0 |
| `threat_score` | float | 위협 인텔 점수 | 0.0 ~ 1.0 |
| `is_false_positive` | boolean | 오탐 여부 | `true` 또는 `false` |
| `decided_at` | string | 결정 시각 (ISO 8601) | `"2025-12-07T03:52:24.123456Z"` |

#### 위험 수준 결정 로직
```
if is_false_positive == true:
    → "Monitor"
elif anomaly_score >= 0.8:
    → "Block"
elif anomaly_score >= 0.5:
    → "Alert"
else:
    → "Monitor"

if threat_score >= 0.95 and risk_level == "Block":
    → "Isolate"
```

### 2.3 MitigationAgent 출력 데이터 구조

**메서드**: `MitigationAgent.execute()`

**입력**:
- `decision`: DecisionAgent 출력
- `log_context`: 원본 로그 컨텍스트

**반환 형식**: Dictionary

```json
{
  "risk_level": "Block",
  "event_id": null,
  "executed_actions": [
    {
      "step": 1,
      "action": "해당 IP를 WAF 차단 목록에 추가 (가상)",
      "status": "simulated",
      "timestamp": "2025-12-07T03:52:24.123456Z"
    },
    {
      "step": 2,
      "action": "관련 액세스 키 또는 세션을 무효화 (가상)",
      "status": "simulated",
      "timestamp": "2025-12-07T03:52:24.123456Z"
    }
  ],
  "finished_at": "2025-12-07T03:52:24.123456Z"
}
```

#### MitigationAgent 출력 필드 상세
| 필드명 | 타입 | 설명 | 가능한 값 |
|--------|------|------|-----------|
| `risk_level` | string | 위험 수준 | `"Monitor"`, `"Alert"`, `"Block"`, `"Isolate"` |
| `event_id` | string/null | 이벤트 ID | 이벤트 ID 또는 `null` |
| `executed_actions` | array | 실행된 조치 목록 | 조치 객체 배열 |
| `finished_at` | string | 완료 시각 (ISO 8601) | `"2025-12-07T03:52:24.123456Z"` |

#### executed_actions 배열 요소 구조
| 필드명 | 타입 | 설명 | 예시 |
|--------|------|------|------|
| `step` | int | 조치 순서 | `1`, `2`, `3` |
| `action` | string | 조치 내용 | `"해당 IP를 WAF 차단 목록에 추가 (가상)"` |
| `status` | string | 조치 상태 | `"simulated"` (현재는 시뮬레이션만) |
| `timestamp` | string | 조치 시각 (ISO 8601) | `"2025-12-07T03:52:24.123456Z"` |

#### 위험 수준별 Playbook
| 위험 수준 | 조치 내용 |
|-----------|-----------|
| **Monitor** | 1. 이벤트를 감사 로그에 기록<br>2. 추가 이상 징후 발생 여부만 모니터링 |
| **Alert** | 1. 보안 관제팀에 알림 전송 (이메일/Slack)<br>2. 해당 사용자 및 IP의 과거 활동 리포트 생성 |
| **Block** | 1. 해당 IP를 WAF 차단 목록에 추가 (가상)<br>2. 관련 액세스 키 또는 세션을 무효화 (가상) |
| **Isolate** | 1. 해당 계정의 API 호출을 일시 중단 (가상)<br>2. 관련 리소스를 격리 네트워크로 이동 (가상)<br>3. 포렌식 분석을 위한 로그 및 스냅샷 보관 (가상) |

---

## 🔄 3. 데이터 흐름도

```
[1차 ML 탐지 결과]
    ↓
[llm_input_data 생성] (Cell 4)
    ↓
[AnalyzerAgent.check_false_positive()]
    ├─ 입력: ml_result, log_context
    └─ 출력: {is_false_positive, confidence_score, analysis_report}
    ↓
[DecisionAgent.decide()]
    ├─ 입력: ml_result, analysis_result, threat_info(optional)
    └─ 출력: {risk_level, reason, anomaly_score, ...}
    ↓
[MitigationAgent.execute()]
    ├─ 입력: decision, log_context
    └─ 출력: {risk_level, executed_actions, finished_at}
```

---

## 📊 4. 실제 데이터 예시

### 4.1 입력 데이터 예시
```json
{
  "log_id": "LOG_001",
  "ml_detection_result": {
    "anomaly_score": 0.960
  },
  "raw_log_context": {
    "eventName": "DescribeVpcs",
    "sourceIPAddress": "235.129.111.105",
    "userAgent": "Unknown",
    "eventTime": "2020-09-28 02:56:14+00:00",
    "awsRegion": "sa-east-1",
    "errorCode": "",
    "errorMessage": "",
    "userIdentity": {
      "type": "IAMUser",
      "arn": "arn:aws:iam::811596193553:user/backup"
    },
    "consecutive_count": 112,
    "window_pattern_count": 101,
    "rolling_10min_count": 112,
    "time_diff_seconds": 1.0,
    "call_rate_per_second": 1.0,
    "is_time_window_anomaly": 1
  }
}
```

### 4.2 AnalyzerAgent 출력 예시
```json
{
  "is_false_positive": false,
  "confidence_score": 0.85,
  "analysis_report": "이 이벤트는 의심스러운 활동으로 판단됩니다. 주요 근거는 다음과 같습니다:\n\n1. 비정상적인 API 호출 패턴: DescribeVpcs API를 101회 연속 호출하는 것은 일반적인 운영 활동으로 보기 어렵습니다.\n\n2. 높은 호출 빈도: 1초당 1회의 일정한 속도로 API를 호출하는 패턴은 자동화된 스크립트나 도구를 사용한 것으로 추정됩니다.\n\n3. 비정상적인 시간대: 새벽 시간대(02:56)에 대량의 API 호출이 발생한 점이 의심스럽습니다.\n\n4. 지역적 특이점: sa-east-1(남미) 리전에서 발생한 활동이 해당 조직의 일반적인 운영 패턴과 일치하는지 확인이 필요합니다.\n\n5. 사용자 계정 의문: 'backup' 사용자가 VPC 정보를 대량으로 조회하는 것이 해당 역할에 적합한지 의문이 듭니다.\n\n6. IP 주소 검증 필요: 소스 IP(235.129.111.105)가 조직의 알려진 IP 범위인지 확인이 필요합니다.\n\n이러한 요소들을 종합적으로 고려할 때, 이 활동은 정찰 단계의 잠재적 보안 위협일 가능성이 높아 보입니다. 추가 조사와 해당 사용자 계정 및 IP 주소에 대한 검증이 필요합니다."
}
```

### 4.3 DecisionAgent 출력 예시
```json
{
  "risk_level": "Block",
  "reason": "높은 위험 점수에 따라 차단(Block)으로 분류됨.",
  "anomaly_score": 0.960,
  "analysis_confidence": 0.85,
  "threat_score": 0.0,
  "is_false_positive": false,
  "decided_at": "2025-12-07T03:52:24.123456Z"
}
```

### 4.4 MitigationAgent 출력 예시
```json
{
  "risk_level": "Block",
  "event_id": null,
  "executed_actions": [
    {
      "step": 1,
      "action": "해당 IP를 WAF 차단 목록에 추가 (가상)",
      "status": "simulated",
      "timestamp": "2025-12-07T03:52:24.123456Z"
    },
    {
      "step": 2,
      "action": "관련 액세스 키 또는 세션을 무효화 (가상)",
      "status": "simulated",
      "timestamp": "2025-12-07T03:52:24.123456Z"
    }
  ],
  "finished_at": "2025-12-07T03:52:24.123456Z"
}
```

---

## 📝 5. 주요 특징

### 5.1 타임윈도우 기반 분석
- **연속 호출 패턴**: `consecutive_count`, `window_pattern_count`
- **호출 속도 분석**: `call_rate_per_second`, `time_diff_seconds`
- **롤링 윈도우**: `rolling_10min_count`

### 5.2 멀티 에이전트 파이프라인
1. **AnalyzerAgent**: LLM 기반 오탐 검증
2. **DecisionAgent**: 위험 수준 결정
3. **MitigationAgent**: 대응 조치 시뮬레이션

### 5.3 데이터 저장 위치
- **입력 데이터**: `/home/sagemaker-user/shared/llm-results/llm_input_data.json`
- **1차 ML 결과**: `/home/sagemaker-user/shared/anomaly_detection_results.csv`
- **이상 데이터만**: `/home/sagemaker-user/shared/anomaly_detection_anomalies.csv`

---

## 🔧 6. 코드 참조 위치

| 항목 | 파일 위치 | 셀 번호 |
|------|-----------|---------|
| 입력 데이터 생성 | `06.anomaly_detect_application_timewindow (1).ipynb` | Cell 4 |
| AnalyzerAgent 정의 | 동일 파일 | Cell 5 |
| DecisionAgent 정의 | 동일 파일 | Cell 5 |
| MitigationAgent 정의 | 동일 파일 | Cell 5 |
| 실제 분석 실행 | 동일 파일 | Cell 7 |

---

## 📌 7. 주의사항

1. **필드 누락 가능성**: `userAgent`, `errorMessage` 등 일부 필드는 원본 로그에 없을 수 있어 `"Unknown"` 또는 빈 문자열로 처리됨
2. **시뮬레이션 모드**: Bedrock 연결 실패 시 `_simulate_analysis()` 메서드로 단순 규칙 기반 판정 수행
3. **JSON 파싱**: LLM 응답 파싱 시 제어 문자 제거 및 정규식 매칭 사용
4. **타임스탬프 형식**: 모든 시간 필드는 ISO 8601 형식 (UTC, Z 접미사)

---

**작성일**: 2025-12-07  
**파일 버전**: `06.anomaly_detect_application_timewindow (1).ipynb`







