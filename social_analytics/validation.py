"""Input validation with explicit, user-facing error messages."""
from __future__ import annotations
from .models import PLATFORMS, Post

class ValidationError(ValueError):
    pass

def validate_post(post):
    if not isinstance(post, Post):
        raise ValidationError("expected a Post instance")
    if not post.id: raise ValidationError("post id is required")
    if post.platform not in PLATFORMS:
        raise ValidationError(f"unsupported platform: {post.platform!r} (allowed: {', '.join(PLATFORMS)})")
    if not post.author: raise ValidationError("author is required")
    if not post.text: raise ValidationError("text is required")
    if len(post.text) > 10000: raise ValidationError("text exceeds 10000 characters")
    for name in ("likes", "shares", "comments", "views", "followers"):
        if getattr(post, name) < 0: raise ValidationError(f"{name} must be >= 0")
    if post.url and not post.url.startswith(("http://", "https://")):
        raise ValidationError("url must start with http:// or https://")
    return post

def validate_post_dict(data):
    if not isinstance(data, dict): raise ValidationError("post payload must be an object")
    for field in ("id", "platform", "author", "text", "created_at"):
        if data.get(field) in (None, ""): raise ValidationError(f"missing required field: {field}")
    try:
        post = Post.from_dict(data)
    except (TypeError, ValueError) as exc:
        raise ValidationError(str(exc)) from exc
    return validate_post(post)

def validate_batch(rows):
    """Return (valid_posts, errors) without aborting on one bad row."""
    valid, errors = [], []
    seen = set()
    for index, row in enumerate(rows):
        try:
            post = validate_post_dict(row)
            if post.id in seen: raise ValidationError(f"duplicate post id: {post.id}")
            seen.add(post.id); valid.append(post)
        except ValidationError as exc:
            errors.append({"index": index, "error": str(exc)})
    return valid, errors

def validate_limit(limit, maximum=1000):
    limit = int(limit)
    if limit <= 0 or limit > maximum:
        raise ValidationError(f"limit must be between 1 and {maximum}")
    return limit

def validate_platform(platform):
    platform = str(platform).strip().lower()
    if platform not in PLATFORMS: raise ValidationError(f"unsupported platform: {platform!r}")
    return platform
