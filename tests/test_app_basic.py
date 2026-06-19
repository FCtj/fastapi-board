def test_board_list_page_loads(client):
    response = client.get('/')

    assert response.status_code == 200
    assert "게시판" in response.text