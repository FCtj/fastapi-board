from tests.helpers import (
 extract_csrf_token,
 extract_first_post_id,
 signup_user,
 login_user,
 create_post   
)

def test_write_page_requires_login(client):
    client.get("/logout")
    
    response = client.get("/write")
    
    assert response.status_code == 401
    assert "로그인이 필요합니다." in response.text

def test_write_page_loads_after_login(logged_in_client):
    response = logged_in_client.get("/write")

    assert response.status_code == 200
    assert "글쓰기" in response.text
    assert 'name="csrf_token"' in response.text

def test_create_post_success(client):
    signup_user(client)
    login_user(client)

    get_response = client.get("/write")
    csrf_token = extract_csrf_token(get_response.text)

    response = client.post(
        "/write",
        data={
            "title": "테스트 제목",
            "content": "테스트 게시글 내용입니다.",
            "csrf_token": csrf_token,
        },
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "http://testserver/"


def test_created_post_appears_in_list(client):
    signup_user(client)
    login_user(client)

    get_response = client.get("/write")
    csrf_token = extract_csrf_token(get_response.text)

    response = client.post(
        "/write",
        data={
            "title": "목록 확인 제목",
            "content": "목록에서 확인할 게시글 내용입니다.",
            "csrf_token": csrf_token,
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert "목록 확인 제목" in response.text

def test_login_session_shows_username_on_list(client):
    signup_user(client, username="sessionuser")
    login_user(client, username="sessionuser")

    response = client.get("/")

    assert response.status_code == 200
    assert "sessionuser님" in response.text

def test_logout_clears_session(client):
    signup_user(client, username="logoutuser")
    login_user(client, username="logoutuser")

    response_before_logout = client.get("/")
    assert "logoutuser님" in response_before_logout.text

    logout_response = client.get("/logout", follow_redirects=True)

    assert logout_response.status_code == 200
    assert "logoutuser님" not in logout_response.text
    assert "로그인" in logout_response.text

def test_owner_can_acess_edit_page(post_client):
    client, post_id = post_client

    response = client.get(f'/board/{post_id}/edit')

    assert response.status_code == 200
    assert "게시글 수정" in response.text

def test_owner_can_update_post(client):
    signup_user(client)
    login_user(client)

    create_response = create_post(
        client,
        title="수정 전 제목",
        content="수정 전 내용입니다."
    )

    post_id = extract_first_post_id(create_response.text)

    get_response = client.get(f"/board/{post_id}/edit")
    csrf_token = extract_csrf_token(get_response.text)

    response = client.post(
        f"/board/{post_id}/edit",
        data={
            "title": "수정 후 제목",
            "content": "수정 후 내용입니다.",
            "csrf_token": csrf_token,
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert "수정 후 제목" in response.text
    assert "수정 후 내용입니다." in response.text

def test_other_user_cannot_access_edit_page(client):
    signup_user(client, username="owner")
    login_user(client, username="owner")

    create_response = create_post(
        client,
        title="권한 테스트 제목",
        content="권한 테스트 내용입니다."
    )

    post_id = extract_first_post_id(create_response.text)

    client.get("/logout")

    signup_user(client, username="other")
    login_user(client, username="other")

    response = client.get(f"/board/{post_id}/edit")

    assert response.status_code == 403
    assert "접근 권한이 없습니다." in response.text

def test_owner_can_delete_post(post_client):
    client, post_id = post_client

    detail_response = client.get(f"/board/{post_id}")
    csrf_token = extract_csrf_token(detail_response.text)

    delete_response = client.post(
        f"/board/{post_id}/delete",
        data={
            "csrf_token": csrf_token,
        },
        follow_redirects=True,
    )

    assert delete_response.status_code == 200
    assert "삭제할 제목" not in delete_response.text

def test_other_user_cannot_delete_post(client):
    signup_user(client, username="onwer")
    login_user(client, username="onwer")

    create_response = create_post(
        client,
        title = "삭제 권한 테스트 제목",
        content = "삭제 권한 테스트 내용입니다."
        )

    post_id = extract_first_post_id(create_response.text)

    client.get('/logout')
    
    signup_user(client, username="other")
    login_user(client, username="other")

    write_reponse = client.get("/write")
    csrf_token = extract_csrf_token(write_reponse.text)
    
    response = client.post(
        f"/board/{post_id}/delete",
        data={
            "csrf_token": csrf_token,
        }
    )
    
    assert response.status_code == 403
    assert "접근 권한이 없습니다." in response.text

def test_search_posts_by_title(logged_in_client):
    create_post(
        logged_in_client,
        title="파이썬 검색 테스트",
        content="검색 테스트 내용입니다."
    )

    create_post(
        logged_in_client,
        title="자바 게시글",
        content="다른 내용입니다."
    )

    response = logged_in_client.get("/?keyword=파이썬")

    assert response.status_code == 200
    assert "파이썬 검색 테스트" in response.text
    assert "자바 게시글" not in response.text

def test_search_posts_by_content(logged_in_client):
    create_post(
        logged_in_client,
        title="첫 번째 글",
        content="FastAPI 관련 내용입니다."
    )

    create_post(
        logged_in_client,
        title="두 번째 글",
        content="Django 관련 내용입니다."
    )

    response = logged_in_client.get("/?keyword=FastAPI")

    assert response.status_code == 200
    assert "첫 번째 글" in response.text
    assert "두 번째 글" not in response.text

def test_search_no_result(logged_in_client):
    create_post(
        logged_in_client,
        title="검색 가능한 글",
        content="내용입니다."
    )

    response = logged_in_client.get("/?keyword=없는검색어")

    assert response.status_code == 200
    assert "등록된 게시글이 없습니다." in response.text
    assert "검색 가능한 글" not in response.text


def test_pagination_second_page(logged_in_client):
    for i in range(11):
        create_post(
            logged_in_client,
            title=f"페이지 테스트 {i}",
            content="페이지네이션 테스트 내용입니다."
        )

    response = logged_in_client.get("/?page=2")

    assert response.status_code == 200
    assert "페이지 테스트 0" in response.text

def test_pagination_first_page_does_not_show_oldest_when_more_than_page_size(logged_in_client):
    for i in range(11):
        create_post(
            logged_in_client,
            title=f"페이지 테스트 {i}",
            content="페이지네이션 테스트 내용입니다."
        )

    response = logged_in_client.get("/?page=1")

    assert response.status_code == 200
    assert "페이지 테스트 10" in response.text
    assert "페이지 테스트 0" not in response.text

def test_pagination_negative_page_treated_as_first_page(logged_in_client):
    create_post(
        logged_in_client,
        title="음수 페이지 테스트",
        content="페이지 번호 보정 테스트입니다."
    )

    response = logged_in_client.get("/?page=-1")

    assert response.status_code == 200
    assert "음수 페이지 테스트" in response.text

def test_post_detail_not_found_returns_404(client):
    response = client.get("/board/999999")

    assert response.status_code == 404
    assert "404 오류" in response.text
    assert "페이지를 찾을 수 없습니다." in response.text

def test_edit_page_requires_login(client):
    response = client.get("/board/1/edit")

    assert response.status_code == 401
    assert "로그인이 필요합니다." in response.text

def test_logged_in_user_edit_not_found_returns_404(logged_in_client):
    response = logged_in_client.get("/board/999999/edit")

    assert response.status_code == 404
    assert "404 오류" in response.text
    assert "페이지를 찾을 수 없습니다." in response.text

def test_other_user_edit_returns_403(client):
    signup_user(client, username="owner")
    login_user(client, username="owner")

    create_response = create_post(
        client,
        title="403 테스트 제목",
        content="403 테스트 내용입니다."
    )

    post_id = extract_first_post_id(create_response.text)

    client.get("/logout")

    signup_user(client, username="other")
    login_user(client, username="other")

    response = client.get(f"/board/{post_id}/edit")

    assert response.status_code == 403
    assert "403 오류" in response.text
    assert "접근 권한이 없습니다." in response.text

def test_search_rejects_too_long_keyword(client):
    response = client.get(
        "/",
        params={
            "keyword": "가" * 101,
        },
    )

    assert response.status_code == 400
    assert "검색어는 100자를 넘을 수 없습니다." in response.text

def test_post_detail_shows_created_and_updated_at(post_client):
    client, post_id = post_client

    response = client.get(f"/board/{post_id}")

    assert response.status_code == 200
    assert "작성일" in response.text
    assert "수정일" in response.text