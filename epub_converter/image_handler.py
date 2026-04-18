import io
import mimetypes
from pathlib import Path

import ebooklib
from PIL import Image

_PASSTHROUGH_FORMATS = {".png", ".jpg", ".jpeg", ".gif"}


def extract_images(book, images_dir: Path, image_format: str = "png") -> dict:
    """Extract all images from an epub book to images_dir.

    Returns a mapping of original epub href -> relative path string
    suitable for use in markdown image references.
    """
    images_dir.mkdir(parents=True, exist_ok=True)
    href_to_path: dict[str, str] = {}

    for item in book.get_items_of_type(ebooklib.ITEM_IMAGE):
        original_name = Path(item.get_name()).name
        stem = Path(original_name).stem
        suffix = Path(original_name).suffix.lower()

        if image_format == "jpg":
            target_suffix = ".jpg"
        else:
            target_suffix = ".png"

        if suffix in _PASSTHROUGH_FORMATS and (
            image_format == "png" or suffix in {".jpg", ".jpeg"}
        ):
            # Write bytes directly for already-compatible formats
            out_name = stem + suffix
            (images_dir / out_name).write_bytes(item.get_content())
        else:
            # Convert via Pillow
            out_name = stem + target_suffix
            img = Image.open(io.BytesIO(item.get_content()))
            if target_suffix == ".jpg":
                if img.mode in ("RGBA", "LA", "P"):
                    img = img.convert("RGB")
                img.save(images_dir / out_name, "JPEG", quality=85)
            else:
                img.save(images_dir / out_name, "PNG")

        # Map both the bare filename and any path variants to the relative ref
        relative_ref = f"images/{out_name}"
        href_to_path[item.get_name()] = relative_ref
        href_to_path[original_name] = relative_ref

    return href_to_path
