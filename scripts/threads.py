"""Publish, edit and verify a venue account through Publora."""

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import quote, urlsplit

import requests

# The launcher runs from the upstream repository.
sys.path.insert(0, str(Path.cwd()))
from lib._env import load_env
from lib.publora_client import PubloraClient, PubloraError

MEDIA_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".mp4": "video/mp4",
    ".mov": "video/quicktime",
}


def delivery_options(parser, allow_draft):
    mode = parser.add_mutually_exclusive_group(required=True)
    if allow_draft:
        mode.add_argument(
            "--draft", action="store_true", help="Save a draft on Publora"
        )
    mode.add_argument("--publish-now", action="store_true")
    mode.add_argument("--schedule", help="ISO 8601 date/time with a timezone offset")


def cli(platform="threads"):
    parser = argparse.ArgumentParser(prog=f"social {platform}", description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("config", help="Check whether local credentials are present")
    commands.add_parser("connections", help="List accounts and connection health")
    commands.add_parser("check", help="Test the configured platform connection")
    post = commands.add_parser(
        "post", help="Create an approved draft, schedule or immediate post"
    )
    post.add_argument("--file", type=Path, required=True, help="UTF-8 text file")
    post.add_argument("--account", help=f"Publora {platform} platform ID")
    post.add_argument(
        "--idempotency-key",
        required=True,
        help="Persist a unique key per approved post",
    )
    post.add_argument(
        "--media-url", action="append", help="Public HTTPS media URL, repeatable"
    )
    delivery_options(post, allow_draft=True)
    edit = commands.add_parser(
        "edit", help="Replace the text of a draft or scheduled post"
    )
    edit.add_argument("post_group_id")
    edit.add_argument("--account", help=f"Current Publora {platform} platform ID")
    edit.add_argument(
        "--file", required=True, type=Path, help="Replacement UTF-8 text file"
    )
    edit.add_argument("--idempotency-key", required=True)
    status = commands.add_parser(
        "status", help="Get the current result for a post group"
    )
    status.add_argument("post_group_id")
    if platform in {"instagram", "threads"}:
        upload = commands.add_parser(
            "attach", help="Upload a local image or video to an existing draft"
        )
        upload.add_argument("post_group_id")
        upload.add_argument("--file", type=Path, required=True)
        publish = commands.add_parser(
            "publish", help="Publish or schedule a draft with attached media"
        )
        publish.add_argument("post_group_id")
        publish.add_argument("--idempotency-key", required=True)
        delivery_options(publish, allow_draft=False)
    return parser


def account_id(parser, args, platform="threads"):
    variable = platform.upper() + "_PLATFORM_ID"
    account = getattr(args, "account", None) or os.getenv(variable, "")
    if not re.fullmatch(rf"{platform}-[A-Za-z0-9_-]+", account):
        parser.error(f"set {variable} to the verified ID for this publishing account")
    return account


def post_text(parser, file):
    content = file.read_text(encoding="utf-8")
    if not content.strip():
        parser.error("post text is empty")
    return content


def delivery_payload(parser, args, *, updating=False):
    if args.publish_now:
        return {"publishNow": True}
    if not args.schedule:
        return {}
    try:
        scheduled = datetime.fromisoformat(args.schedule)
    except ValueError:
        parser.error("--schedule expects ISO 8601 with a timezone offset")
    # Update has no requireFutureSchedule: leave time for the platform to accept the request.
    margin = 60 if updating else 5
    if scheduled.tzinfo is None or scheduled <= datetime.now(UTC) + timedelta(
        seconds=margin
    ):
        parser.error(
            f"--schedule needs a timezone and a time more than {margin} seconds ahead"
        )
    time = scheduled.astimezone(UTC).isoformat().replace("+00:00", "Z")
    if updating:
        return {"status": "scheduled", "scheduledTime": time}
    return {"scheduledTime": time, "requireFutureSchedule": True}


def post_payload(parser, args, platform="threads"):
    account = account_id(parser, args, platform)
    payload = {"content": post_text(parser, args.file), "platforms": [account]}
    if platform == "instagram" and not args.draft and not args.media_url:
        parser.error(
            "Instagram requires media. Pass --media-url or create a draft and use attach"
        )
    payload.update(delivery_payload(parser, args))
    if args.media_url:
        payload["mediaUrls"] = args.media_url
    return payload


def publora_request(method, path, key, **kwargs):
    headers = {"x-publora-key": key, **kwargs.pop("headers", {})}
    response = requests.request(
        method,
        PubloraClient.BASE_URL + path,
        headers=headers,
        timeout=45,
        allow_redirects=False,
        **kwargs,
    )
    try:
        data = response.json()
    except ValueError:
        raise RuntimeError(
            f"Publora returned HTTP {response.status_code} without a JSON response"
        ) from None
    if not response.ok or response.is_redirect or data.get("success") is False:
        raise RuntimeError(
            f"Publora HTTP {response.status_code}: {data.get('code', 'request failed')}"
        )
    return data


def get_post(key, post_group_id):
    return publora_request("GET", "/get-post/" + quote(post_group_id, safe=""), key)


def check_target(post, account):
    if post.get("platforms") != [account]:
        raise RuntimeError("Post group must target exactly the configured account")


def edit_post(parser, args, key, platform="threads"):
    account = account_id(parser, args, platform)
    content = post_text(parser, args.file)
    previous = get_post(key, args.post_group_id)
    check_target(previous, account)
    if previous.get("status") not in {"draft", "scheduled"}:
        parser.error("only draft or scheduled posts are editable through this command")
    publora_request(
        "PUT",
        "/update-post/" + quote(args.post_group_id, safe=""),
        key,
        json={"content": content},
        headers={"Idempotency-Key": args.idempotency_key},
    )
    updated = get_post(key, args.post_group_id)
    check_target(updated, account)
    posts = updated.get("posts", [])
    if len(posts) != 1 or posts[0].get("content") != content:
        raise RuntimeError(
            "Publora accepted the update, but the replacement text could not be verified"
        )
    return updated


def upload_attachment(parser, args, key, platform):
    account = account_id(parser, args, platform)
    source = args.file
    content_type = MEDIA_TYPES.get(source.suffix.lower())
    if not content_type or not source.is_file() or not source.stat().st_size:
        parser.error("use a nonempty JPEG, PNG, WebP, MP4 or MOV file")
    previous = get_post(key, args.post_group_id)
    check_target(previous, account)
    if previous.get("status") != "draft":
        parser.error("attachments can only be added to a draft")
    with source.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()[:16]
        stem = (
            re.sub(r"[^A-Za-z0-9_-]", "", source.stem.replace(" ", "_"))[:64] or "media"
        )
        file_name = f"{stem}-{digest}{source.suffix.lower()}"
        if any(
            item.get("sourceFileName") == file_name
            for item in previous.get("media", [])
        ):
            parser.error(
                "this file is already attached; inspect the draft before uploading again"
            )
        stream.seek(0)
        upload = publora_request(
            "POST",
            "/get-upload-url",
            key,
            json={
                "fileName": file_name,
                "contentType": content_type,
                "postGroupId": args.post_group_id,
            },
        )
        url = upload["uploadUrl"]
        if urlsplit(url).scheme != "https":
            raise RuntimeError("Publora did not return a secure media upload URL")
        try:
            response = requests.put(
                url,
                data=stream,
                headers={"Content-Type": content_type},
                timeout=120,
                allow_redirects=False,
            )
        except requests.RequestException:
            raise RuntimeError(
                f"Media upload outcome is unknown for draft {args.post_group_id}"
            ) from None
    if not 200 <= response.status_code < 300:
        raise RuntimeError(
            f"Media upload failed with HTTP {response.status_code} for draft {args.post_group_id}"
        )
    result = publora_request(
        "POST", "/complete-media/" + quote(upload["mediaId"], safe=""), key
    )
    if result.get("mediaFile", {}).get("status") != "ready":
        raise RuntimeError(
            f"Media could not be verified for draft {args.post_group_id}"
        )
    return result


def publish_draft(parser, args, key, platform):
    account = account_id(parser, args, platform)
    previous = get_post(key, args.post_group_id)
    check_target(previous, account)
    if previous.get("status") not in {"draft", "scheduled"}:
        parser.error("only a draft or scheduled post can be submitted")
    if not previous.get("media"):
        parser.error("attach at least one image or video first")
    if any(item.get("status") != "ready" for item in previous["media"]):
        parser.error("wait for all media to be ready before submitting")
    return publora_request(
        "PUT",
        "/update-post/" + quote(args.post_group_id, safe=""),
        key,
        json=delivery_payload(parser, args, updating=True),
        headers={"Idempotency-Key": args.idempotency_key},
    )


def main():
    platform = os.getenv("SOCIAL_PUBLORA_PLATFORM", "threads")
    parser = cli(platform)
    args = parser.parse_args()
    load_env()
    key = os.getenv("PUBLORA_API_KEY")
    if args.action == "config":
        names = ["PUBLORA_API_KEY", platform.upper() + "_PLATFORM_ID"]
        if platform == "threads":
            names.extend(("APIFY_TOKEN", "PIXFARO_TOKEN"))
        for name in names:
            print(f"{name}: {'set' if os.getenv(name) else 'unset'}")
        return
    if not key:
        parser.error("set PUBLORA_API_KEY in the private local venue .env file")
    if args.action == "connections":
        fields = (
            "platformId",
            "username",
            "displayName",
            "connectionStatus",
            "tokenStatus",
        )
        venue_account = (
            os.getenv(platform.upper() + "_PLATFORM_ID")
            if os.getenv("SOCIAL_VENUE")
            else None
        )
        result = [
            {field: item[field] for field in fields if field in item}
            for item in PubloraClient(api_key=key).list_connections()
            if str(item.get("platformId", "")).startswith(platform + "-")
            and (not venue_account or item.get("platformId") == venue_account)
        ]
    elif args.action == "check":
        account = account_id(parser, args, platform)
        result = publora_request(
            "POST", "/test-connection/" + quote(account, safe=""), key
        )
        if result.get("status") != "ok":
            raise RuntimeError(
                f"Connection check for {account} failed: {result.get('message', 'unknown status')}"
            )
        result = {
            field: result.get(field)
            for field in ("platformId", "username", "status", "tokenExpiresIn")
        }
    elif args.action == "post":
        payload = post_payload(parser, args, platform)
        result = publora_request(
            "POST",
            "/create-post",
            key,
            json=payload,
            headers={"Idempotency-Key": args.idempotency_key},
        )
    elif args.action == "edit":
        result = edit_post(parser, args, key, platform)
    elif args.action == "attach":
        result = upload_attachment(parser, args, key, platform)
    elif args.action == "publish":
        result = publish_draft(parser, args, key, platform)
    else:
        account = (
            account_id(parser, args, platform) if os.getenv("SOCIAL_VENUE") else None
        )
        result = get_post(key, args.post_group_id)
        if account:
            check_target(result, account)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (
        OSError,
        ValueError,
        RuntimeError,
        PubloraError,
        requests.RequestException,
    ) as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1)
