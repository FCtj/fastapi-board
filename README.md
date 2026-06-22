# FastAPI Board

FastAPI, Jinja2, PostgreSQL, SQLAlchemy, Alembic을 사용한 서버 사이드 렌더링 게시판 프로젝트입니다.

단순 CRUD 구현을 넘어서 세션 인증, 작성자 권한 검사, CSRF 방어, XSS 방어, 검색, 페이지네이션, 댓글 기능, Docker 개발 환경, Alembic migration, pytest 자동 테스트까지 포함하여 실무형 백엔드 구조를 연습하는 것을 목표로 했습니다.

자세한 설계 의도와 트러블슈팅 내용은 [포트폴리오 문서](docs/portfolio.md)에 정리했습니다.

---

## 주요 기능

### 인증

- 회원가입
- 로그인 / 로그아웃
- `SessionMiddleware` 기반 세션 인증
- 로그인 사용자 조회 dependency 분리
- 로그인 필수 기능을 위한 `require_login` dependency 분리

### 게시글

- 게시글 목록 조회
- 게시글 상세 조회
- 게시글 작성 / 수정 / 삭제
- 게시글 작성자만 수정 / 삭제 가능
- 제목 및 내용 검색
- 페이지네이션
- 게시글 작성일 / 수정일 관리
- 게시글 수정 시 `updated_at` 자동 갱신

### 댓글

- 로그인 사용자 댓글 작성
- 게시글 상세 페이지 댓글 목록 조회
- 댓글 작성자만 수정 / 삭제 가능
- 댓글 작성일 / 수정일 관리
- 수정된 댓글에 `수정됨` 표시
- 댓글 작성 / 수정 / 삭제 시 CSRF 검증
- 게시글 삭제 시 연결된 댓글도 함께 삭제되도록 ORM cascade 적용

### 보안

- CSRF token 생성 및 검증
- CSRF 검증 실패 시 `403 Forbidden` 처리
- Jinja2 autoescape 기반 XSS 방어
- 사용자 입력 출력 시 `|safe` 사용 회피
- 게시글 / 댓글 줄바꿈은 CSS `white-space: pre-wrap`으로 처리
- 보안 헤더 적용
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `Referrer-Policy: strict-origin-when-cross-origin`

### 운영 및 개발 환경

- Docker / Docker Compose 기반 개발 환경
- PostgreSQL 사용
- Alembic 기반 DB schema migration
- Health Check: `/health`
- Readiness Check: `/ready`
- 요청 로그 기록
- Makefile 기반 실행 명령 관리

---

## 기술 스택

| 구분 | 기술 |
|---|---|
| Language | Python |
| Backend | FastAPI |
| Template | Jinja2 |
| ORM | SQLAlchemy 2.0 |
| Database | PostgreSQL |
| Migration | Alembic |
| Test | pytest, httpx |
| Container | Docker, Docker Compose |
| Frontend | HTML, CSS |

---

## 프로젝트 구조

```text
fastapi-board/
├── app/
│   ├── main.py                    # FastAPI 앱 생성, middleware, 예외 처리
│   ├── config.py                  # 환경변수 기반 설정 관리
│   ├── database.py                # SQLAlchemy engine / session 설정
│   ├── models.py                  # User, Post, Comment ORM 모델
│   ├── dependencies.py            # 로그인 사용자 조회 / 로그인 필수 처리
│   ├── csrf.py                    # CSRF token 생성 / 검증
│   ├── flash.py                   # Flash message 처리
│   ├── templates.py               # Jinja2 템플릿 설정
│   ├── logging_config.py          # 로깅 설정
│   ├── routers/
│   │   ├── auth.py                # 회원가입 / 로그인 / 로그아웃
│   │   ├── board.py               # 게시글 목록 / 상세 / CRUD
│   │   └── comment.py             # 댓글 작성 / 수정 / 삭제
│   ├── services/
│   │   ├── auth_service.py        # 인증 관련 비즈니스 로직
│   │   ├── board_service.py       # 게시글 관련 비즈니스 로직
│   │   └── comment_service.py     # 댓글 관련 비즈니스 로직
│   └── validators/
│       ├── auth_validator.py      # 인증 입력값 검증
│       ├── board_validator.py     # 게시글 / 검색 / 페이지 입력값 검증
│       └── comment_validator.py   # 댓글 입력값 검증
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
│   ├── test_comment_flow.py
│   ├── test_comment_service.py
│   ├── test_comment_validator.py
│   ├── test_xss_security.py
│   └── ...
├── alembic/
│   └── versions/
├── docs/
│   └── portfolio.md
├── Dockerfile
├── docker-compose.yml
├── docker-compose.override.yml
├── Makefile
├── requirements.txt
├── .env.example
└── README.md
```

---

## 설계 방향

프로젝트의 책임을 아래 계층으로 분리했습니다.

| 계층 | 역할 |
|---|---|
| Router | HTTP 요청/응답, dependency 처리, redirect, 템플릿 렌더링 |
| Service | 게시글/댓글 생성·수정·삭제, 조회, 권한 검사 등 비즈니스 로직 |
| Validator | 사용자 입력값 검증 및 공백 제거 등 정규화 |
| Model | DB 테이블과 매핑되는 SQLAlchemy ORM 모델 |
| Dependency | 로그인 사용자 조회, 로그인 필요 여부 검사 |
| Template | 서버 사이드 렌더링 및 사용자 화면 구성 |

입력값 검증 실패는 `ValidationResult` 객체로 반환하여, 사용자가 작성한 값을 유지한 채 form을 다시 렌더링하도록 구성했습니다.

반면 로그인 실패, 권한 부족, CSRF 실패, 존재하지 않는 리소스처럼 보안 또는 리소스 접근 문제는 HTTP 예외로 처리합니다.

```text
입력값 오류          → form 재렌더링 + 400
로그인 필요          → 401
작성자 권한 없음     → 403
CSRF 검증 실패       → 403
게시글/댓글 없음     → 404
```

---

## 데이터베이스

주요 테이블은 다음과 같습니다.

```text
users
posts
comments
alembic_version
```

### User

```text
id
username
password_hash
created_at
```

### Post

```text
id
title
content
user_id
created_at
updated_at
```

### Comment

```text
id
content
post_id
user_id
created_at
updated_at
```

게시글과 댓글은 다음 관계를 가집니다.

```text
User 1 ─── N Post
User 1 ─── N Comment
Post 1 ─── N Comment
```

게시글 삭제 시 연결된 댓글도 함께 삭제되도록 `Post.comments`에 cascade 정책을 적용했습니다.

```python
cascade="all, delete-orphan"
```

---

## 실행 방법

### 1. 환경변수 설정

`.env.example`을 복사해서 `.env` 파일을 생성합니다.

```bash
cp .env.example .env
```

예시:

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@db:5432/fastapi_board
TEST_DATABASE_URL=postgresql+psycopg2://postgres:postgres@db:5432/fastapi_board_test
SECRET_KEY=change-this-to-a-random-secret-key
APP_ENV=local
LOG_LEVEL=INFO
```

`.env`는 민감정보가 포함될 수 있으므로 Git에 올리지 않습니다.

---

### 2. Docker 실행

개발 환경 실행:

```bash
docker compose up --build -d
```

또는 Makefile 사용:

```bash
make up
```

컨테이너 상태 확인:

```bash
docker compose ps
```

---

### 3. Alembic migration 적용

```bash
make migrate
```

또는:

```bash
docker compose exec web alembic upgrade head
```

현재 migration 확인:

```bash
docker compose exec web alembic current
docker compose exec web alembic heads
```

---

### 4. 접속

```text
http://localhost:8000
```

Health Check:

```text
http://localhost:8000/health
```

Readiness Check:

```text
http://localhost:8000/ready
```

---

## Makefile 명령어

```bash
make up                # Docker 컨테이너 실행
make down              # Docker 컨테이너 종료
make logs              # 컨테이너 로그 확인
make ps                # 컨테이너 상태 확인
make shell             # web 컨테이너 shell 접속
make db                # PostgreSQL 접속
make migrate           # Alembic migration 적용
make revision m="msg"  # Alembic revision 생성
make test              # SQLite 기반 빠른 테스트
make test-integration  # PostgreSQL 통합 테스트
make test-all          # 전체 테스트
make coverage          # 테스트 coverage 확인
```

---

## 테스트

이 프로젝트는 pytest를 사용합니다.

테스트는 두 종류로 분리했습니다.

```text
SQLite 기반 빠른 테스트
→ validator / service / router flow 중심

PostgreSQL 통합 테스트
→ 실제 DB 연결 및 Alembic migration 적용 확인
```

### 빠른 테스트

```bash
make test
```

또는:

```bash
docker compose exec web pytest -m "not integration" -v
```

### PostgreSQL 통합 테스트

```bash
make test-integration
```

또는:

```bash
docker compose exec web pytest -m integration -v
```

### 전체 테스트

```bash
make test-all
```

### Coverage

```bash
make coverage
```

---

## 테스트 범위

- 회원가입 / 로그인 / 로그아웃 흐름
- 로그인하지 않은 사용자 접근 제한
- 게시글 작성 / 수정 / 삭제
- 게시글 작성자 권한 검사
- 검색어 검증 및 검색
- 페이지네이션
- CSRF token 누락 및 불일치 처리
- XSS escape 처리
- 게시글 service 계층 로직
- 댓글 작성 / 수정 / 삭제
- 댓글 작성자 권한 검사
- 댓글 수정 시 `updated_at` 갱신
- 게시글 삭제 시 댓글 cascade 삭제
- PostgreSQL migration 적용 확인

---

## 보안 처리

### 세션 인증

`SessionMiddleware`를 사용해 로그인 상태를 세션에 저장합니다.

```text
로그인 성공
→ session["user_id"] 저장

로그인 필요 기능
→ require_login dependency로 보호
```

### CSRF 방어

form GET 요청 시 CSRF token을 생성하여 session에 저장합니다.

```text
GET form page
→ csrf_token 생성
→ session 저장
→ hidden input에 삽입

POST form submit
→ csrf_token 제출
→ session token과 비교
→ 불일치 또는 누락 시 403
```

### XSS 방어

게시글과 댓글 출력 시 Jinja2 autoescape를 유지합니다.

```html
{{ post.content }}
{{ comment.content }}
```

`|safe`를 사용하지 않고, 줄바꿈은 CSS로 처리합니다.

```css
white-space: pre-wrap;
```

---

## 트러블슈팅

### Docker 환경변수 변경이 반영되지 않는 문제

`.env`의 `DATABASE_URL`을 수정했지만 애플리케이션이 이전 DB를 바라보는 문제가 있었습니다.

Docker Compose의 `env_file` 값은 컨테이너 생성 시점에 주입되므로, `.env` 변경 후에는 컨테이너 재생성이 필요합니다.

```bash
docker compose down
docker compose up --build -d
```

또는:

```bash
docker compose up -d --force-recreate
```

---

### Alembic과 테스트 DB URL 충돌

PostgreSQL 통합 테스트에서 `TEST_DATABASE_URL`을 전달했지만 Alembic이 개발 DB URL을 사용하는 문제가 있었습니다.

해결을 위해 Alembic config에 명시적으로 주입된 `sqlalchemy.url`을 우선 사용하고, 없을 때만 `settings.database_url`을 사용하도록 구성했습니다.

```python
def get_database_url() -> str:
    configured_url = config.get_main_option("sqlalchemy.url")

    if configured_url and configured_url != "driver://user:pass@localhost/dbname":
        return configured_url

    return settings.database_url
```

---

### CSRF token 누락 시 422가 먼저 발생하는 문제

처음에는 다음처럼 선언했습니다.

```python
csrf_token: str = Form(...)
```

이 경우 CSRF token이 누락되면 FastAPI가 라우터 함수에 들어가기 전에 `422 Unprocessable Entity`를 반환합니다.

프로젝트에서는 CSRF 실패를 `403 Forbidden`으로 통일하기 위해 다음처럼 변경했습니다.

```python
csrf_token: str = Form("")
```

그리고 `validate_csrf_token()` 내부에서 직접 403을 발생시키도록 구성했습니다.

---

### 검색어 input에 URL 인코딩 문자열이 노출된 문제

검색 input value에 `urlencode`를 사용하니 `%EA%B0%80...` 같은 문자열이 화면에 표시되는 문제가 있었습니다.

잘못된 코드:

```html
<input value="{{ keyword | urlencode }}">
```

수정:

```html
<input value="{{ keyword }}">
```

`urlencode`는 페이지네이션처럼 URL query string을 직접 만들 때만 사용합니다.

```html
<a href="?page=2&keyword={{ keyword | urlencode }}">다음</a>
```

---

### 기존 데이터가 있는 테이블에 `updated_at` 추가

기존 게시글 데이터가 있는 상태에서 `nullable=False` 컬럼을 바로 추가하면 migration이 실패할 수 있습니다.

그래서 아래 순서로 처리했습니다.

```text
1. nullable=True로 컬럼 추가
2. 기존 데이터의 updated_at을 created_at으로 채움
3. nullable=False로 변경
```

예시:

```python
def upgrade() -> None:
    op.add_column(
        "posts",
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )

    op.execute(
        "UPDATE posts SET updated_at = created_at WHERE updated_at IS NULL"
    )

    op.alter_column(
        "posts",
        "updated_at",
        nullable=False,
    )
```

---

## 학습 포인트

- FastAPI routing 및 dependency injection
- Jinja2 기반 서버 사이드 렌더링
- SessionMiddleware를 활용한 세션 인증
- CSRF token 생성 및 검증 흐름
- SQLAlchemy 2.0 스타일 `Mapped`, `mapped_column`
- SQLAlchemy relationship 및 cascade 정책
- Alembic을 통한 DB schema migration
- PostgreSQL과 SQLite 테스트 DB 분리
- pytest fixture 구성
- router 테스트와 service 테스트의 역할 분리
- Docker Compose 기반 개발 환경
- health check / readiness check
- Jinja2 autoescape 기반 XSS 방어
- 보안 헤더 적용

---

## 향후 확장 방향

- `@username` 기반 사용자 언급 기능
- 언급 알림 / 읽음 처리
- 관리자 권한 및 회원 관리
- REST API router 추가
- 파일 첨부 기능
- 댓글 페이징
- 배포 환경 구성