import re
import warnings
from pathlib import Path

import ebooklib
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
from ebooklib import epub
from markdownify import markdownify

from .image_handler import extract_images

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-") or "untitled"


def _collapse_blank_lines(text: str) -> str:
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _rewrite_images(soup: BeautifulSoup, href_map: dict) -> None:
    for img in soup.find_all("img"):
        src = img.get("src", "")
        # Try exact match, then basename match
        new_src = href_map.get(src) or href_map.get(Path(src).name)
        if new_src:
            img["src"] = new_src


def convert_epub(epub_path: str, output_dir: str, image_format: str = "png") -> Path:
    book = epub.read_epub(epub_path, options={"ignore_ncx": True})

    # Determine book title for output folder
    titles = book.get_metadata("DC", "title")
    title = titles[0][0] if titles else Path(epub_path).stem
    book_slug = slugify(title)

    book_dir = Path(output_dir) / book_slug
    images_dir = book_dir / "images"
    book_dir.mkdir(parents=True, exist_ok=True)

    href_map = extract_images(book, images_dir, image_format=image_format)

    # Iterate spine items in order
    spine_ids = [item_id for item_id, _ in book.spine]
    chapter_num = 0
    chapters = []

    for item_id in spine_ids:
        item = book.get_item_with_id(item_id)
        if item is None or item.get_type() != ebooklib.ITEM_DOCUMENT:
            continue

        chapter_num += 1
        content = item.get_content().decode("utf-8", errors="replace")
        soup = BeautifulSoup(content, "lxml")

        _rewrite_images(soup, href_map)

        body = soup.find("body")
        html_fragment = str(body) if body else str(soup)

        md = markdownify(html_fragment, heading_style="ATX", strip=["script", "style"])
        md = _collapse_blank_lines(md)

        # Derive chapter slug: first heading > <title> tag > generic fallback
        first_heading = soup.find(re.compile(r"^h[1-6]$"))
        if first_heading and first_heading.get_text(strip=True):
            chapter_title = first_heading.get_text(strip=True)
        elif soup.title and soup.title.get_text(strip=True):
            chapter_title = soup.title.get_text(strip=True)
        else:
            chapter_title = f"chapter-{chapter_num}"
        chapter_slug = slugify(chapter_title)

        filename = f"chapter-{chapter_num:02d}-{chapter_slug}.md"
        (book_dir / filename).write_text(md, encoding="utf-8")
        chapters.append((filename, chapter_num))

    return book_dir, chapters
