"""
Profile picture storage helpers: reading uploads, validating and re-encoding
images, saving them for a user, importing the 42 avatar, and removing files.
"""

import logging
from io import BytesIO
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4

import httpx
from fastapi import HTTPException, UploadFile, status
from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.models import User

logger = logging.getLogger(__name__)

PATH_PROFILE_PICTURE = Path("/app/downloads/profile-picture")
FORTY_TWO_AVATAR_HOST_SUFFIX = ".intra.42.fr"

MAX_SIZE = 5 * 1024 * 1024
MAX_DIMENSION = 512
MAX_PIXELS = 40_000_000
CHUNK_SIZE = 64 * 1024

ALLOWED_FORMATS: dict[str, str] = {
    "PNG": ".png",
    "JPEG": ".jpeg",
}

EXT_TO_MIME: dict[str, str] = {
    ".png": "image/png",
    ".jpeg": "image/jpeg",
}

_unsupported = HTTPException(
    status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
    detail="the file must be a valid PNG or JPEG image",
)


def read_upload_limited(file: UploadFile, max_size: int = MAX_SIZE) -> bytes:
    """
    Read an upload in chunks and stop as soon as it exceeds `max_size`,
    so an oversized file is never fully loaded in memory.
    """
    if file.size is not None and file.size > max_size:
        raise _too_large(max_size)

    buffer = BytesIO()
    while chunk := file.file.read(CHUNK_SIZE):
        if buffer.tell() + len(chunk) > max_size:
            raise _too_large(max_size)
        buffer.write(chunk)
    return buffer.getvalue()


def _too_large(max_size: int) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
        detail=f"the file must not exceed {max_size // (1024 * 1024)}MB",
    )


def process_image(data: bytes) -> tuple[bytes, str]:
    """
    Check that `data` really is a PNG/JPEG image,
    then re-encode it: auto-rotate, downscale and drop all metadata.

    Returns the new image bytes and the file extension to use.
    """
    try:
        with Image.open(BytesIO(data)) as probe:
            if probe.format not in ALLOWED_FORMATS:
                raise _unsupported
            if probe.width * probe.height > MAX_PIXELS:
                raise _unsupported
            probe.verify()

        with Image.open(BytesIO(data)) as img:
            fmt = img.format
            img.load()
            img = ImageOps.exif_transpose(img)
            img.thumbnail((MAX_DIMENSION, MAX_DIMENSION))

            out = BytesIO()
            if fmt == "JPEG":
                img.convert("RGB").save(out, format="JPEG", quality=85)
            else:
                if img.mode not in ("RGB", "RGBA", "L", "LA", "P"):
                    img = img.convert("RGBA")
                img.save(out, format="PNG", optimize=True)
    except HTTPException:
        raise
    except (
        UnidentifiedImageError,
        Image.DecompressionBombError,
        OSError,
        SyntaxError,
        ValueError,
    ):
        raise _unsupported

    return out.getvalue(), ALLOWED_FORMATS[fmt]


def remove_profile_picture_file(filename: str | None) -> None:
    """Delete a stored profile picture, ignoring files that are already gone."""
    if not filename:
        return
    try:
        (PATH_PROFILE_PICTURE / filename).unlink(missing_ok=True)
    except OSError:
        pass


def save_profile_picture(user: User, data: bytes, db: Session) -> None:
    """
    Validate and re-encode `data`, store it as the user's new profile picture
    and delete the previous file.

    If anything fails before the commit, the new file is cleaned up and the
    user keeps their previous picture.
    """
    image_bytes, ext = process_image(data)

    filename = f"{uuid4()}{ext}"
    dest = PATH_PROFILE_PICTURE / filename
    old_filename = user.profile_picture

    try:
        dest.write_bytes(image_bytes)
        user.profile_picture = filename
        db.commit()
    except Exception:
        db.rollback()
        dest.unlink(missing_ok=True)
        raise
    remove_profile_picture_file(old_filename)


def _forty_two_avatar_url(profile: dict) -> str | None:
    """Pick the avatar URL from a /v2/me payload, only if it is a 42 HTTPS URL."""
    image = profile.get("image") or {}
    url = (image.get("versions") or {}).get("large") or image.get("link")
    if not isinstance(url, str):
        return None

    parsed = urlparse(url)
    host = parsed.hostname or ""
    if parsed.scheme != "https" or not host.endswith(FORTY_TWO_AVATAR_HOST_SUFFIX):
        return None
    return url


async def _download_limited(
    client: httpx.AsyncClient,
    url: str,
    max_size: int = MAX_SIZE,
    headers: dict[str, str] | None = None,
) -> bytes | None:
    """Stream a download and give up as soon as it exceeds `max_size`."""
    async with client.stream("GET", url, headers=headers, timeout=5.0) as res:
        if res.status_code != 200:
            logger.warning("download of %s answered HTTP %s", url, res.status_code)
            return None
        buffer = bytearray()
        async for chunk in res.aiter_bytes():
            buffer += chunk
            if len(buffer) > max_size:
                logger.warning("download of %s exceeds %s bytes", url, max_size)
                return None
        return bytes(buffer)


async def import_42_profile_picture(
    client: httpx.AsyncClient,
    profile: dict,
    user: User,
    db: Session,
    access_token: str | None = None,
) -> None:
    """
    Best-effort import of the 42 avatar as the user's profile picture.
    Never raises: a failure here must not block the login.

    The 42 CDN refuses anonymous requests (403): the user's 42 access token
    is sent as a Bearer token. It only goes to a 42 HTTPS host (checked by
    _forty_two_avatar_url) and redirects are not followed.
    """
    if user.profile_picture is not None:
        return
    url = _forty_two_avatar_url(profile)
    if url is None:
        return

    headers = {"Authorization": f"Bearer {access_token}"} if access_token else None

    try:
        data = await _download_limited(client, url, headers=headers)
        if data is None:
            logger.warning("42 avatar download refused or failed for user %s", user.id)
            return
        await run_in_threadpool(save_profile_picture, user, data, db)
    except Exception:
        logger.warning("could not import 42 avatar for user %s", user.id, exc_info=True)
