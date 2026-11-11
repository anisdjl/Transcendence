"""
Profile picture storage helpers: reading uploads, validating and re-encoding
images, and removing files from disk.
"""

from io import BytesIO
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from PIL import Image, ImageOps, UnidentifiedImageError

PATH_PROFILE_PICTURE = Path("/app/downloads/profile-picture")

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
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, SyntaxError, ValueError):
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
