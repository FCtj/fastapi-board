# FastAPI Board

FastAPI 기반의 실무형 게시판 프로젝트입니다.

단순 CRUD 게시판을 넘어서 회원가입, 로그인, 세션 인증, 작성자 권한, CSRF 방어, 입력값 검증, 예외 처리, 로깅, 테스트 코드까지 포함하는 Python 백엔드 포트폴리오 프로젝트입니다.

## 주요 기능

- 회원가입 / 로그인 / 로그아웃
- 세션 기반 인증
- 게시글 목록 조회
- 게시글 상세 조회
- 게시글 작성 / 수정 / 삭제
- 작성자 권한 검사
- 검색 기능
- 페이지네이션
- Flash Message
- CSRF 방어
- XSS 방어를 고려한 템플릿 출력
- 공통 에러 페이지
- 요청 로깅
- Health Check / Readiness Check
- Docker 기반 개발 환경
- PostgreSQL 연동
- Alembic 기반 DB migration
- pytest 기반 자동 테스트

## 기술 스택

### Backend

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Alembic
- Jinja2

### Security

- bcrypt password hashing
- SessionMiddleware
- CSRF token
- HTTPException handler

### Test

- pytest
- FastAPI TestClient
- SQLite test database
- pytest-cov

### Etc

- python-dotenv
- logging
- Docker
- Docker Compose

## 프로젝트 구조

```text
fastapi-board/
├── app/
│   ├── main.py              # FastAPI 앱 생성, 미들웨어, 예외 핸들러, health check
│   ├── config.py            # 환경변수 기반 설정 관리
│   ├── database.py          # SQLAlchemy engine/session 설정
│   ├── models.py            # SQLAlchemy ORM 모델
│   ├── dependencies.py      # 인증 관련 dependency
│   ├── csrf.py              # CSRF token 생성/검증
│   ├── flash.py             # flash message 처리
│   ├── templates.py         # Jinja2 템플릿 설정
│   ├── logging_config.py    # 로깅 설정
│   ├── routers/
│   │   ├── auth.py          # 회원가입/로그인/로그아웃 라우터
│   │   └── board.py         # 게시판 라우터
│   ├── services/
│   │   ├── auth_service.py  # 인증 비즈니스 로직
│   │   └── board_service.py # 게시판 비즈니스 로직
│   └── validators/
│       ├── auth_validator.py
│       └── board_validator.py
├── templates/
│   ├── base.html
│   ├── auth/
│   ├── board/
│   └── errors/
├── static/
│   └── style.css
├── tests/
│   ├── conftest.py
│   ├── helpers.py
│   ├── test_auth_flow.py
│   ├── test_board_flow.py
│   ├── test_board_service.py
│   ├── test_xss_security.py
│   └── ...
├── alembic/
├── docker-compose.yml
├── docker-compose.override.yml
├── Dockerfile
├── Makefile
├── requirements.txt
└── README.md
```

## 인증 및 보안

- `SessionMiddleware`를 사용한 세션 기반 인증
- 로그인 사용자만 글 작성/수정/삭제 가능
- 게시글 수정/삭제는 작성자만 가능
- CSRF token을 세션에 저장하고 form 제출 시 검증
- Jinja2 autoescape를 활용하여 XSS 위험 완화
- 게시글 내용 줄바꿈은 `white-space: pre-wrap` CSS로 처리하여 `|safe` 사용을 피함
- 주요 보안 헤더 적용
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `Referrer-Policy: strict-origin-when-cross-origin`

## 데이터베이스

개발 환경에서는 PostgreSQL을 사용하며, SQLAlchemy ORM으로 모델을 정의합니다.

DB 스키마 변경은 `Base.metadata.create_all()`이 아니라 Alembic migration으로 관리합니다.

주요 테이블:

- `users`
- `posts`

`posts` 테이블은 게시글 생성일과 수정일을 관리합니다.

- `created_at`
- `updated_at`

## 실행 방법

## Docker 개발 환경 실행

이 프로젝트는 Docker Compose를 통해 FastAPI 애플리케이션과 PostgreSQL을 함께 실행합니다.

### 1. 환경변수 설정

`.env.example`을 참고하여 `.env` 파일을 생성합니다.

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@db:5432/fastapi_board
TEST_DATABASE_URL=postgresql+psycopg2://postgres:postgres@db:5432/fastapi_board_test
SECRET_KEY=your-random-secret-key
APP_ENV=local
LOG_LEVEL=INFO### 3. 환경변수 설정

`.env.example`을 복사해서 `.env` 파일을 생성합니다.

```bash
cp .env.example .env
```

`.env` 예시:

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=fastapi_board
DATABASE_URL=postgresql+psycopg2://postgres:postgres@db:5432/fastapi_board
SECRET_KEY=your-random-secret-key
APP_ENV=local
LOG_LEVEL=INFO
```

Docker Compose 내부에서는 FastAPI 컨테이너가 `db` 서비스명으로 PostgreSQL에 접근합니다.
호스트에서 직접 Alembic을 실행하려면 임시로 `DATABASE_URL`의 호스트를 `localhost:5433`으로 바꿔야 합니다.

### 4. DB 마이그레이션

```bash
alembic upgrade head
```

### 5. 서버 실행

```bash
uvicorn app.main:app --reload
```

브라우저에서 접속합니다.

```text
http://127.0.0.1:8000
```

## Docker 실행

개발용 PostgreSQL과 FastAPI 앱을 함께 실행합니다.

```bash
docker compose up --build
```

Docker Compose는 PostgreSQL을 호스트의 `5433` 포트로 노출합니다. 로컬 PostgreSQL이 `5432`를 사용 중이어도 충돌하지 않도록 하기 위한 설정입니다.

컨테이너 내부에서 Alembic 마이그레이션을 실행합니다.

```bash
docker compose exec web alembic upgrade head
```

브라우저에서 접속합니다.

```text
http://127.0.0.1:8000
```

DB 데이터는 Docker volume `fastapi-board_pgdata`에 저장됩니다.

## 테스트 실행

전체 테스트 실행:

```bash
pytest
```

특정 테스트 파일 실행:

```bash
pytest tests/test_board_flow.py
```

특정 테스트 함수 실행:

```bash
pytest tests/test_board_flow.py::test_create_post_success -v
```

커버리지 확인:

```bash
pytest --cov=app
```

HTML 커버리지 리포트 생성:

```bash
pytest --cov=app --cov-report=html
```

## 구현 시 신경 쓴 부분

### 1. 라우터와 서비스 계층 분리

라우터는 HTTP 요청/응답과 템플릿 렌더링을 담당하고, 게시글 생성/수정/삭제 및 사용자 인증 로직은 service 계층으로 분리했습니다.

### 2. 입력값 검증 분리

게시글 작성/수정, 회원가입/로그인 입력값 검증을 validator 계층으로 분리했습니다. 이를 통해 검증 정책 변경과 단위 테스트가 쉬워지도록 구성했습니다.

### 3. 세션 기반 인증

로그인 성공 시 세션에 사용자 정보를 저장하고, 로그인 필수 기능은 `require_login` 의존성을 통해 보호했습니다.

### 4. 작성자 권한 검사

게시글 수정/삭제는 작성자만 가능하도록 `post.user_id`와 현재 로그인 사용자의 `id`를 비교해 권한을 검사했습니다.

### 5. CSRF 방어

세션 쿠키 기반 인증의 CSRF 위험을 줄이기 위해 서버에서 CSRF 토큰을 생성하고, form 제출 시 hidden input으로 전달된 토큰과 세션의 토큰을 비교하도록 구현했습니다.

### 6. 예외 처리

401, 403, 404, 500 에러를 공통 에러 페이지로 처리했습니다. 사용자에게는 안전한 메시지를 보여주고, 서버 로그에는 실제 예외 정보를 남기도록 구성했습니다.

### 7. 테스트 코드

validator 단위 테스트와 FastAPI TestClient 기반 통합 테스트를 작성했습니다. 회원가입, 로그인, 글 작성, 수정, 삭제, 검색, 페이지네이션, 권한 검사, 에러 페이지를 테스트합니다.

## 향후 개선 계획

- Docker Compose 개발/운영 설정 분리
- Nginx reverse proxy 구성
- PostgreSQL 테스트 DB 도입
- 관리자 기능 추가
- 댓글 기능 추가
- 파일 업로드 기능 추가
- 배포용 설정 분리
- CI 테스트 자동화

## PostgreSQL DB 생성 예시

```bash
createdb fastapi_board
```

## 트러블슈팅 기록

프로젝트를 진행하면서 발생한 주요 문제와 해결 과정을 정리했습니다.

### Docker 환경변수 변경이 반영되지 않는 문제

`.env`의 `DATABASE_URL`을 수정했지만 애플리케이션이 계속 이전 DB를 바라보는 문제가 있었습니다.

원인은 Docker Compose의 `env_file` 값이 컨테이너 생성 시점에 주입되기 때문이었습니다. 이미 실행 중인 컨테이너는 `.env` 변경 사항을 자동으로 반영하지 않습니다.

해결 방법:

```bash
docker compose down
docker compose up --build -d
````

---

## 2. Alembic과 테스트 DB URL 충돌 문제

```md
### Alembic과 테스트 DB URL 충돌 문제

PostgreSQL 통합 테스트에서 `TEST_DATABASE_URL`을 주입했지만 Alembic이 계속 개발 DB URL을 사용하는 문제가 있었습니다.

원인은 `alembic/env.py`에서 무조건 `settings.database_url`을 사용하도록 설정되어 있었기 때문입니다.

해결 방법:

Alembic config에 명시적으로 주입된 `sqlalchemy.url`이 있으면 그 값을 우선 사용하고, 없을 때만 `.env`의 `DATABASE_URL`을 사용하도록 수정했습니다.

```python
def get_database_url() -> str:
    configured_url = config.get_main_option("sqlalchemy.url")

    if configured_url and configured_url != "driver://user:pass@localhost/dbname":
        return configured_url

    return settings.database_url