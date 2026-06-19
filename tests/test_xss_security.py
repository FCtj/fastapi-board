from tests.helpers import create_post, extract_first_post_id


def test_post_detail_escapes_script_tag(logged_in_client):
    malicious_title = '<script>alert("title")</script>'
    malicious_content = '<script>alert("content")</script>'

    create_response = create_post(
        logged_in_client,
        title=malicious_title,
        content=malicious_content,
    )

    post_id = extract_first_post_id(create_response.text)

    response = logged_in_client.get(f"/board/{post_id}")

    assert response.status_code == 200

    assert malicious_title not in response.text
    assert malicious_content not in response.text

    assert "&lt;script&gt;" in response.text


def test_board_list_escapes_script_tag_in_title(logged_in_client):
    malicious_title = '<script>alert("list")</script>'

    create_response = create_post(
        logged_in_client,
        title=malicious_title,
        content="목록 XSS 테스트 내용입니다.",
    )

    assert create_response.status_code == 200

    response = logged_in_client.get("/")

    assert response.status_code == 200

    assert malicious_title not in response.text
    assert "&lt;script&gt;" in response.text

def test_search_keyword_is_escaped_in_input_value(client):
    malicious_keyword = '"><script>alert("search")</script>'

    response = client.get(
        "/",
        params={
            "keyword": malicious_keyword,
        },
    )

    assert response.status_code == 200

    assert malicious_keyword not in response.text
    assert "&lt;script&gt;" in response.text