import json
import threading
import urllib.error
import urllib.request

import pytest

from ask_my_docs.web import AskApp, create_server


def write_demo_docs(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "git.md").write_text(
        "A commit saves a snapshot of the project. Use git push to upload commits.",
        encoding="utf-8",
    )
    (docs / "http.md").write_text(
        "Status code 404 means not found. GET asks for a resource.",
        encoding="utf-8",
    )
    return docs


@pytest.fixture()
def base_url(tmp_path):
    server = create_server(docs_dir=write_demo_docs(tmp_path), host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    try:
        yield f"http://{host}:{port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def post_json(url, payload):
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read().decode("utf-8"))


def test_home_page_is_served(base_url):
    with urllib.request.urlopen(base_url + "/", timeout=10) as response:
        assert response.status == 200
        assert response.headers["Content-Type"].startswith("text/html")
        body = response.read().decode("utf-8")
    assert "Ask My Docs" in body
    assert "/api/ask" in body


def test_health_returns_ok(base_url):
    with urllib.request.urlopen(base_url + "/health", timeout=10) as response:
        assert response.status == 200
        assert json.loads(response.read().decode("utf-8")) == {"status": "ok"}


def test_ask_returns_answer_and_sources(base_url):
    status, data = post_json(base_url + "/api/ask", {"question": "What does status code 404 mean?"})
    assert status == 200
    assert data["mode"] == "hybrid"
    assert "not found" in data["answer"]
    assert data["sources"] == ["http.md"]
    assert data["results"][0]["source"] == "http.md"


def test_ask_accepts_each_mode(base_url):
    for mode in ("keyword", "vector", "hybrid"):
        status, data = post_json(base_url + "/api/ask", {"question": "git push upload commits", "mode": mode})
        assert status == 200
        assert data["mode"] == mode
        assert data["sources"] == ["git.md"]


def test_ask_rejects_empty_and_unknown_mode(base_url):
    status, data = post_json(base_url + "/api/ask", {"question": "   "})
    assert status == 400
    assert "question" in data["error"].lower()
    status, data = post_json(base_url + "/api/ask", {"question": "git", "mode": "magic"})
    assert status == 400
    assert "mode" in data["error"].lower()


def test_ask_rejects_bad_json_and_unknown_path(base_url):
    request = urllib.request.Request(
        base_url + "/api/ask", data=b"not json", headers={"Content-Type": "application/json"}, method="POST"
    )
    with pytest.raises(urllib.error.HTTPError) as error:
        urllib.request.urlopen(request, timeout=10)
    assert error.value.code == 400
    with pytest.raises(urllib.error.HTTPError) as error:
        urllib.request.urlopen(base_url + "/nope", timeout=10)
    assert error.value.code == 404


def test_app_rejects_a_folder_without_documents(tmp_path):
    with pytest.raises(ValueError):
        AskApp(docs_dir=tmp_path)
