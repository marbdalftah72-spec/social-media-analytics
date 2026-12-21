"""In-memory store with JSON persistence."""
from __future__ import annotations
import json
from pathlib import Path
from .validation import validate_post, ValidationError
from .models import Post

class PostStore:
    def __init__(self, posts=None):
        self._posts = {}
        for post in posts or []:
            self.add(post)

    def add(self, post, replace=False):
        validate_post(post)
        if post.id in self._posts and not replace:
            raise ValidationError(f"duplicate post id: {post.id}")
        self._posts[post.id] = post
        return post

    def add_many(self, posts, replace=False):
        added, errors = 0, []
        for post in posts:
            try: self.add(post, replace=replace); added += 1
            except ValidationError as exc: errors.append(str(exc))
        return {"added": added, "errors": errors}

    def get(self, post_id):
        return self._posts.get(str(post_id))

    def remove(self, post_id):
        return self._posts.pop(str(post_id), None) is not None

    def clear(self):
        self._posts.clear()

    def all(self):
        return sorted(self._posts.values(), key=lambda p: (p.created_at, p.id))

    def __len__(self): return len(self._posts)
    def __contains__(self, post_id): return str(post_id) in self._posts
    def __iter__(self): return iter(self.all())

    def filter(self, platform=None, author=None, hashtag=None, keyword=None, since=None, until=None):
        rows = self.all()
        if platform: rows = [p for p in rows if p.platform == platform.lower()]
        if author: rows = [p for p in rows if p.author.lower() == author.lstrip("@").lower()]
        if hashtag: rows = [p for p in rows if hashtag.lstrip("#").lower() in p.hashtags]
        if keyword: rows = [p for p in rows if keyword.lower() in p.text.lower()]
        if since: rows = [p for p in rows if p.created_at >= since]
        if until: rows = [p for p in rows if p.created_at <= until]
        return rows

    def save(self, path):
        path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"version": 1, "posts": [p.to_dict() for p in self.all()]}
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return path

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        rows = data.get("posts", data) if isinstance(data, dict) else data
        store = cls()
        for row in rows:
            row = {k: v for k, v in row.items() if k not in ("engagement", "engagement_rate")}
            store.add(Post.from_dict(row))
        return store
