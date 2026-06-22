# FastAPI Board 포트폴리오 문서

## 1. 프로젝트 개요

FastAPI, PostgreSQL, SQLAlchemy, Alembic을 사용하여 구현한 서버 사이드 렌더링 게시판 프로젝트입니다.

단순 CRUD 기능 구현을 넘어서 인증, 권한 검사, CSRF 방어, XSS 방어, 검색, 페이지네이션, 댓글, Docker 기반 개발 환경, DB migration, pytest 테스트까지 포함하여 실제 백엔드 서비스 개발 흐름을 연습하는 것을 목표로 했습니다.

---

## 2. 프로젝트 목표

이 프로젝트의 목표는 단순히 게시판 화면을 만드는 것이 아니라, 백엔드 개발에서 자주 사용하는 구조와 문제 해결 방식을 직접 적용하는 것이었습니다.

주요 목표는 다음과 같습니다.

- FastAPI 기반 웹 애플리케이션 구조 이해
- Jinja2 기반 서버 사이드 렌더링 경험
- 세션 인증 및 권한 검사 구현
- SQLAlchemy ORM 기반 DB 모델링
- Alembic migration을 통한 schema 변경 관리
- 입력값 검증과 form 재렌더링 처리
- CSRF/XSS 등 기본 보안 요소 적용
- pytest를 사용한 자동 테스트 환경 구축
- Docker Compose 기반 개발 환경 구성

---

## 3. 사용 기술

| 구분 | 기술 |
|---|---|
| Language | Python |
| Backend Framework | FastAPI |
| Template Engine | Jinja2 |
| ORM | SQLAlchemy 2.0 |
| Database | PostgreSQL |
| Migration | Alembic |
| Testing | pytest, httpx |
| Container | Docker, Docker Compose |
| View | HTML, CSS |

---

## 4. 아키텍처 및 계층 분리

프로젝트는 라우터에 모든 로직을 몰아넣지 않고 책임을 분리했습니다.

```text
HTTP Request
    ↓
Router
    ↓
Validator / Dependency
    ↓
Service
    ↓
SQLAlchemy ORM
    ↓
PostgreSQL
```

### Router

Router는 HTTP 요청과 응답 흐름을 담당합니다.

- URL path parameter 처리
- Form 데이터 수신
- 로그인 dependency 적용
- CSRF 검증 호출
- 템플릿 렌더링
- RedirectResponse 반환
- Flash message 설정

### Service

Service는 비즈니스 로직과 DB 처리를 담당합니다.

- 게시글 생성 / 수정 / 삭제
- 댓글 생성 / 수정 / 삭제
- 게시글 / 댓글 조회
- 작성자 권한 검사
- DB commit / rollback
- SQLAlchemyError를 서비스 예외로 변환

### Validator

Validator는 사용자 입력값 검증과 정규화를 담당합니다.

- 공백 제거
- 최소 / 최대 길이 검증
- 검색어 길이 검증
- 페이지 번호 보정
- ValidationResult 반환

이 프로젝트는 Jinja2 기반 form 애플리케이션이므로, 입력 오류가 발생했을 때 예외를 바로 발생시키는 대신 ValidationResult를 반환하는 방식을 사용했습니다.

그 결과 사용자가 입력한 내용을 유지하면서 오류 메시지와 함께 form을 다시 렌더링할 수 있습니다.

### Dependency

Dependency는 인증 관련 공통 로직을 분리합니다.

```text
get_current_user
→ 로그인 사용자가 있으면 User 반환
→ 없으면 None 반환

require_login
→ 로그인 사용자가 없으면 401 반환
→ 있으면 User 반환
```

---

## 5. 주요 기능

### 회원 인증

- 회원가입
- 로그인
- 로그아웃
- 세션 기반 인증
- 로그인 사용자 조회
- 로그인 필수 기능 보호

### 게시글

- 목록 조회
- 상세 조회
- 작성
- 수정
- 삭제
- 작성자 권한 검사
- 검색
- 페이지네이션
- 생성일 / 수정일 관리

### 댓글

- 게시글 상세 화면 댓글 목록 표시
- 로그인 사용자 댓글 작성
- 댓글 수정
- 댓글 삭제
- 댓글 작성자만 수정 / 삭제
- 댓글 작성일 / 수정일 표시
- 수정된 댓글 `수정됨` 표시
- 게시글 삭제 시 연결된 댓글 cascade 삭제

---

## 6. 데이터 모델 설계

### 관계 구조

```text
User 1 ─── N Post
User 1 ─── N Comment
Post 1 ─── N Comment
```

### Post와 Comment 관계

댓글은 게시글에 종속된 데이터로 판단했습니다.

```text
게시글 삭제
→ 해당 게시글의 댓글도 함께 삭제
```

이를 위해 `Post.comments` relationship에 다음 cascade 정책을 적용했습니다.

```python
cascade="all, delete-orphan"
```

이 설정을 통해 게시글이 삭제될 때 연결된 댓글이 고아 데이터로 남지 않도록 처리했습니다.

### ForeignKey와 Relationship 구분

댓글 모델에서 다음 값은 DB에 실제 저장되는 외래키 컬럼입니다.

```text
post_id
user_id
```

반면 다음은 SQLAlchemy ORM에서 객체 탐색을 쉽게 하기 위한 relationship입니다.

```text
post
user
```

예를 들어 댓글에서 게시글 작성자를 조회할 때:

```python
comment.post
comment.user
```

처럼 객체 형태로 접근할 수 있습니다.

---

## 7. 인증 및 보안

### 세션 인증

`SessionMiddleware`를 이용해 로그인 상태를 관리했습니다.

```text
로그인 성공
→ session에 user_id 저장

로그인 필요 기능 접근
→ require_login dependency 실행
→ 인증되지 않은 경우 401 반환
```

### CSRF 방어

CSRF token을 세션에 저장하고 form 제출 시 비교 검증합니다.

```text
GET form page
→ CSRF token 생성
→ session에 저장
→ HTML hidden input에 삽입

POST form submit
→ csrf_token 제출
→ session token과 비교
→ 누락 또는 불일치 시 403 반환
```

CSRF token 누락 시 FastAPI가 먼저 422를 반환하지 않도록:

```python
csrf_token: str = Form("")
```

형태로 수신하고, 애플리케이션의 검증 함수에서 직접 403을 반환하도록 구성했습니다.

### XSS 방어

Jinja2 autoescape를 유지하고, 사용자 입력값 출력에 `|safe`를 사용하지 않았습니다.

```html
{{ post.content }}
{{ comment.content }}
```

게시글과 댓글의 줄바꿈은 HTML을 직접 허용하지 않고 CSS로 처리했습니다.

```css
white-space: pre-wrap;
```

### 권한 검사

게시글과 댓글 수정/삭제는 작성자만 가능하도록 구현했습니다.

```text
게시글 수정/삭제
→ post.user_id == current_user.id 확인

댓글 수정/삭제
→ comment.user_id == current_user.id 확인
```

권한이 없는 사용자는 `403 Forbidden`을 반환합니다.

---

## 8. DB Migration 전략

DB schema 변경은 `Base.metadata.create_all()` 방식이 아니라 Alembic migration으로 관리했습니다.

```text
모델 변경
→ alembic revision --autogenerate
→ 생성된 migration 파일 검토
→ alembic upgrade head
```

이 방식으로 schema 변경 이력을 코드로 관리하고, 개발 DB와 테스트 DB에 동일한 migration을 적용할 수 있도록 구성했습니다.

### updated_at 추가 시 기존 데이터 처리

기존 데이터가 있는 테이블에 `nullable=False` 컬럼을 바로 추가하면 migration이 실패할 수 있습니다.

그래서 다음 순서로 안전하게 변경했습니다.

```text
1. nullable=True로 컬럼 추가
2. 기존 row의 updated_at 값을 created_at으로 채움
3. nullable=False로 변경
```

---

## 9. 테스트 전략

테스트는 역할에 따라 나눴습니다.

```text
Validator Test
→ 입력값 검증 규칙 확인

Service Test
→ DB 변경, 권한 검사, 정렬, 삭제 등 핵심 로직 확인

Router Flow Test
→ 실제 사용자 요청 흐름 확인

PostgreSQL Integration Test
→ 실제 DB 연결 및 Alembic migration 적용 확인
```

### SQLite 기반 빠른 테스트

빠른 피드백을 위해 `tmp_path` 기반 SQLite 테스트 DB를 사용합니다.

```text
테스트 실행
→ 임시 SQLite DB 생성
→ 테이블 생성
→ 테스트 수행
→ DB 제거
```

### PostgreSQL 통합 테스트

실제 운영 DB와 가까운 환경을 검증하기 위해 PostgreSQL 통합 테스트를 분리했습니다.

- `TEST_DATABASE_URL` 사용
- Alembic migration 자동 적용
- 테스트 종료 후 `TRUNCATE`로 데이터 초기화

---

## 10. 주요 트러블슈팅

### Docker 환경변수 변경이 적용되지 않음

`.env` 파일을 수정했지만 실행 중인 컨테이너가 이전 환경변수를 계속 사용했습니다.

원인은 Docker Compose의 `env_file` 값이 컨테이너 생성 시점에 주입되기 때문이었습니다.

해결:

```bash
docker compose down
docker compose up --build -d
```

또는:

```bash
docker compose up -d --force-recreate
```

### Alembic이 테스트 DB가 아닌 개발 DB를 사용함

통합 테스트에서 테스트 DB URL을 주입했는데도 Alembic이 개발 DB URL을 사용하는 문제가 있었습니다.

원인은 `alembic/env.py`가 무조건 `settings.database_url`만 사용하도록 구성되어 있었기 때문입니다.

해결 방식:

```text
1순위: Alembic config에 명시적으로 주입된 sqlalchemy.url
2순위: settings.database_url
```

### CSRF token 누락 시 422 응답 발생

`Form(...)`을 사용하면 CSRF token 누락 시 FastAPI validation이 먼저 동작해 422가 반환됐습니다.

CSRF 실패를 보안 오류로 보고 403으로 통일하기 위해 `Form("")`로 받도록 변경했습니다.

### 검색 input에 URL 인코딩 문자열 노출

검색 input의 `value`에 `urlencode`를 사용해 `%EA%B0%80...` 값이 보이는 문제가 있었습니다.

해결:

```text
input value
→ {{ keyword }}

URL query string
→ {{ keyword | urlencode }}
```

---

## 11. 프로젝트를 통해 배운 점

- FastAPI의 dependency injection 구조
- 서버 사이드 렌더링과 JSON API 구조의 차이
- form 기반 입력 검증과 API 입력 검증의 차이
- 세션 인증과 CSRF 방어 흐름
- SQLAlchemy 2.0 ORM 모델 작성 방식
- ForeignKey와 relationship의 역할 차이
- Alembic migration 관리
- Docker 환경변수 적용 방식
- SQLite와 PostgreSQL 테스트 분리
- service 테스트와 router flow 테스트의 역할 차이
- XSS 방어를 위한 autoescape와 `|safe` 사용 주의점
- 테스트 fixture 구조화

---

## 12. 이력서 및 면접 설명용 요약

### 이력서용 요약

FastAPI, Jinja2, PostgreSQL, SQLAlchemy, Alembic 기반의 서버 사이드 렌더링 게시판 프로젝트입니다. 세션 인증, 작성자 권한 검사, CSRF/XSS 방어, 게시글·댓글 CRUD, 검색, 페이지네이션, Docker 개발 환경, pytest 자동 테스트를 구현했습니다.

### 면접 설명용 요약

FastAPI와 PostgreSQL을 사용해 서버 사이드 렌더링 게시판을 구현했습니다. 단순 CRUD뿐 아니라 세션 인증, 작성자 권한 검사, CSRF/XSS 방어, 댓글 기능, Alembic migration, Docker 환경, pytest 테스트까지 포함했습니다.

라우터에는 HTTP 요청/응답과 템플릿 렌더링을 두고, 게시글과 댓글의 DB 로직은 service 계층으로 분리했습니다. 또한 form 입력 오류는 ValidationResult를 반환해 기존 입력값을 유지한 채 화면을 다시 보여주도록 구성했습니다.

---

## 13. 향후 확장 계획

- `@username` 사용자 언급 기능
- 언급 알림 및 읽음 처리
- 관리자 권한과 회원 관리
- REST API router 추가
- 파일 첨부 기능
- 댓글 페이지네이션
- 배포 환경 구성
- CI 기반 자동 테스트 실행