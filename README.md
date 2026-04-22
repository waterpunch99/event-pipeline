# Event Pipeline

이벤트 로그 파이프라인입니다.  

핵심 흐름은 아래와 같습니다.

**이벤트 생성 → raw 저장 → 정규화/검증 → PostgreSQL 적재 → SQL 분석 → 차트 저장**

---

## 1. 프로젝트 개요

이 프로젝트는 아래 기능을 수행합니다.

- 랜덤 이벤트 생성
- raw 이벤트를 JSONL 파일로 저장
- 저장된 raw 파일을 다시 읽어 검증 및 정규화
- PostgreSQL `events` 테이블에 적재
- SQL 쿼리 기반 집계
- matplotlib으로 차트 이미지 저장



---

## 2. 기술 스택

- Python
- PostgreSQL 15
- Docker / Docker Compose
- matplotlib
- python-dotenv
- boto3 (raw 파일 S3 업로드 확장용)

---

## 3. 디렉토리 구조

    event-pipeline/
    ├── README.md
    ├── docker-compose.yml
    ├── Dockerfile
    ├── requirements.txt
    ├── .env.example
    ├── Makefile
    ├── src/
    │   ├── main.py
    │   ├── config.py
    │   ├── generator.py
    │   ├── raw_sink.py
    │   ├── s3_sink.py
    │   ├── transform.py
    │   ├── models.py
    │   ├── db.py
    │   ├── loader.py
    │   └── analyze.py
    ├── sql/
    │   ├── init.sql
    │   └── queries/
    │       ├── event_count_by_type.sql
    │       ├── daily_active_users.sql
    │       ├── purchase_amount_by_day.sql
    │       ├── error_rate_by_day.sql
    │       └── page_view_to_purchase_ratio_by_day.sql
    ├── data/
    │   ├── raw/
    │   └── processed/
    ├── charts/
    

---

## 4. 파이프라인 흐름

### Step 1. 이벤트 생성
`generator.py`에서 랜덤 이벤트를 생성합니다.

구현한 이벤트 타입은 다음 3가지입니다.

- `page_view`
- `purchase`
- `error`

조회 이벤트가 가장 많이 발생하고 구매와 에러는 상대적으로 적게 발생하도록 비율을 설정했습니다.

- `page_view`: 60%
- `purchase`: 25%
- `error`: 15%

공통 필드:
- `event_id`
- `event_time`
- `user_id`
- `session_id`
- `event_type`
- `device_type`
- `country`

이벤트별 필드:
- `page_view`: `page_url`, `referrer`
- `purchase`: `product_id`, `amount`, `currency`
- `error`: `error_code`, `error_message`

이렇게 설계한 이유는 이벤트 타입에 따라 필요한 필드가 달라지는 상황을 간단하게 보여주기 위해서입니다.

### Step 2. 로그 저장
생성한 이벤트는 먼저 `data/raw/` 디렉토리에 JSONL 형식으로 저장합니다.  
이후 `src/loader.py`가 raw 파일을 다시 읽고 처리 완료 후 `data/processed/`로 이동시킵니다.

예시:
- `data/raw/events_20260423_101500.jsonl`

최종 저장소는 postgreSQL을 사용했습니다.

선택 이유:
- 필드별 저장이 자연스럽습니다.
- 스키마 기반 저장 구조를 명확하게 보여주기 좋습니다.
- SQL 집계 및 분석에 적합합니다.
- Docker Compose로 함께 실행하기 쉽습니다.

또한 generator가 만든 데이터를 바로 DB에 넣지 않고 raw 파일 단계를 둔 이유는 생성 저장 적재를 분리해서 파이프라인 구조를 더 명확하게 보여주기 위해서입니다. raw 파일이 남기 때문에 디버깅과 재처리 흐름도 설명하기 쉽습니다.

### Step 3. 데이터 집계 분석
아래 5개 SQL을 작성했습니다.

- 이벤트 타입별 발생 횟수
- 일자별 사용자 수
- 일자별 구매 금액 합계
- 일자별 에러 비율
- 일자별 page_view 대비 purchase 비율

과제 요구사항은 최소 2개였지만 단순 건수뿐 아니라 서비스 운영 관점도 보여주고 싶어서 몇 가지를 추가했습니다.

### Step 4. Docker 실행
`docker-compose.yml`을 작성하여 `docker compose up` 한 번으로 전체 스택이 실행되도록 구성했습니다.

- PostgreSQL 컨테이너 실행
- 앱 컨테이너 실행
- DB 초기화
- 이벤트 생성
- 적재
- 분석 및 차트 생성

### Step 5. 결과 시각화
`src/analyze.py`에서 SQL 결과를 읽어 PNG 차트 파일로 저장합니다.

예시:
- `charts/event_count_by_type.png`
- `charts/daily_active_users.png`
- `charts/purchase_amount_by_day.png`
- `charts/error_rate_by_day.png`
- `charts/page_view_to_purchase_ratio_by_day.png`

matplotlib을 선택한 이유는 별도 설정 없이 `docker compose up`만으로 결과물을 재현할 수 있게 하기 위해서입니다.

---

## 5. 스키마 설명

`events` 테이블은 이벤트 타입별 테이블을 따로 나누지 않고 하나의 테이블에 공통 필드와 nullable 컬럼을 함께 두는 방식으로 설계했습니다.

주요 컬럼:
- 공통: `event_id`, `event_time`, `user_id`, `session_id`, `event_type`, `device_type`, `country`
- page_view용: `page_url`, `referrer`
- purchase용: `product_id`, `amount`, `currency`
- error용: `error_code`, `error_message`

추가로 아래 인덱스를 두었습니다.

- `event_time`
- `event_type`
- `user_id`
- `session_id`

### 테이블을 이렇게 설계한 이유
이번 과제에서는 이벤트 적재와 분석 흐름을 빠르게 설명하는 것이 중요하다고 판단해서 단일 테이블을 선택했습니다.  
대신 `event_type`에 따라 필요한 필드는 `transform.py`에서 검증하도록 했습니다.

즉 DB 구조는 단순하게 유지하고 데이터 품질은 애플리케이션 레이어에서 보완하는 방향으로 구현했습니다.

---

## 6. 데이터 정규화 / 검증

`src/transform.py`에서 raw 이벤트를 PostgreSQL 적재용 레코드로 변환합니다.

검증 내용:
- 공통 필수 필드 존재 여부
- 허용된 이벤트 타입인지 확인
- `event_time` 형식 검증
- 이벤트 타입별 필수 필드 검증
  - `page_view` → `page_url`
  - `purchase` → `product_id`, `amount`, `currency`
  - `error` → `error_code`, `error_message`

검증 실패 이벤트는 현재는 skip 하도록 했습니다.

이렇게 한 이유는 이번 프로젝 범위에서는 최소한의 품질 검증 흐름을 보여주는 것이 더 중요하다고 판단했기 때문입니다.

---

## 7. 실행 방법

### 사전 준비
- Git
- Docker
- Docker compose
- Docker Desktop

Docker Desktop 실행 후 아래 순서로 진행합니다.

### 실행 순서

    git clone <깃허브_레포_URL>
    cd event-pipeline
    cp .env.example .env
    docker compose up --build

### 실행 결과
정상 실행되면 PostgreSQL 초기화, 이벤트 생성, raw 저장, DB 적재, SQL 분석, 차트 생성까지 한 번에 수행됩니다.



### 번외 실행 방법

    make up

### 실행 후 기대 결과
정상 실행되면 아래가 자동으로 수행됩니다.

1. PostgreSQL 컨테이너 실행
2. `events` 테이블 생성
3. 이벤트 생성
4. raw JSONL 파일 저장
5. raw 파일 다시 읽기
6. 검증/정규화 후 DB 적재
7. SQL 분석 실행
8. 차트 PNG 파일 저장
9. 처리 완료된 raw 파일은 `data/processed/`로 이동

### 종료

    docker compose down

볼륨 포함 삭제:

    docker compose down -v

또는

    make clean

---

## 8. 구현하면서 고민한 점

이번 과제에서는 전체 흐름을 가장 단순하고 재현 가능하게 구현하는 데 집중해 로컬 파일과 PostgreSQL 기반의 작은 배치 파이프라인으로 구성했습니다.  
다만 generator가 만든 이벤트를 바로 DB에 넣지 않고 raw 파일로 한 번 저장한 뒤 다시 읽어 적재하도록 분리한 것은 수집 단계와 적재 단계를 나누어 데이터 흐름을 더 명확하게 관리하기 위한 결정이었습니다.  
이렇게 해두면 처리 전 원본 데이터를 남길 수 있고 이후 재처리나 저장소 확장 같은 요구사항이 생겨도 구조를 비교적 단순하게 확장할 수 있다고 생각했습니다.


### 1) 이벤트 타입별 테이블 분리 대신 단일 테이블을 선택한 이유
이벤트별 테이블을 나누는 방식도 가능했지만 이번 프로젝트 범위에서는 설명 복잡도가 커진다고 판단했습니다.  
그래서 하나의 `events` 테이블로 두고 타입별 검증은 애플리케이션에서 처리했습니다.

### 2) 시각화 방식을 어떻게 할지 고민
다른 도구들도 고려했지만 이번 과제에서는 설치/설정 비용보다 재현성이 더 중요하다고 생각했습니다.  
그래서 SQL 결과를 바로 차트 이미지로 저장하는 방식을 택했습니다.

### 3) 재현 가능성을 위해 seed를 고정
랜덤 데이터라도 과제 시연이나 디버깅 시 결과가 너무 달라지면 설명이 어렵다고 생각해서 `seed=42`를 사용했습니다.

---

## 9. 구현하면서 부족하다고 느낀 점

현재 구조는 raw 파일을 읽어 한 번에 적재하는 단순한 배치 처리 방식입니다.  
시간이 더 있었다면 중복 처리 방지, 실패 이벤트 분리, 재처리 기준 관리 같은 운영 관점의 보완을 먼저 하고 싶었습니다.  
이번 구현에서는 `event_id`를 primary key로 두고 중복 적재를 일부 방지했지만 실패 데이터 분리나 처리 이력 관리까지는 확장하지 못했습니다.

### 1) Dead-letter 처리 미구현
현재는 invalid 이벤트를 skip 합니다.  
시간이 더 있었다면 아래 중 하나를 구현했을 것입니다.

- `invalid_events.jsonl` 파일로 별도 저장
- `invalid_events` 테이블에 실패 사유와 함께 저장

### 2) 테스트 코드 미구현
이번 제출물에는 단위 테스트나 통합 테스트를 포함하지 못했습니다.  
추가한다면 아래를 우선 작성했을 것입니다.

- `transform.py` 검증 로직 테스트
- `generator.py` 이벤트 생성 테스트
- DB 적재 integration test

### 3) 대시보드 고도화 미구현
현재는 정적 PNG 차트만 생성합니다.  
시간이 더 있었다면 Metabase 같은 도구를 붙여 대시보드 형태로 확장했을 것입니다.

---

## 10. Optional 구현 내용

raw 파일을 로컬에 저장하는 기본 파이프라인 외에 `ENABLE_S3_UPLOAD=true`일 때 S3로 업로드할 수 있도록 `src/s3_sink.py`를 추가했습니다.

필수 요구사항은 아니지만 raw 저장소를 로컬 파일 시스템에서 객체 스토리지로 확장할 수 있는 방향을 보여주고 싶어서 넣었습니다.  
기본 실행에는 영향을 주지 않도록 optional 하게 분리했습니다.

---

## 11. 마무리

이 과제에서는 이벤트 생성, 저장, 적재, 분석, 시각화까지 이어지는 작은 데이터 파이프라인을 구현했습니다.  
모든 기능을 복잡하게 넣기보다는 왜 이런 구조를 선택했는지와 어떤 부분을 단순화했는지를 명확하게 설명할 수 있도록 구성하는 데 집중했습니다.
