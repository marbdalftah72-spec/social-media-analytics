# Changelog

## 0.1.0 — 2026-12-20

- Initial release of HTTP-like routing (no server required)
status, body = api.handle_request("GET", "/competitors?brands=acme,rivalco")
status, body = api.handle_request("POST", "/posts", {
    "id": "99", "platform": "twitter", "author": "acme",
    "text": "Great news #launch", "created_at": "2026-01-13T09:00:00Z",
    "likes": 120, "views": 4000})
```: source, tests, docs and examples (Python standard library only).
