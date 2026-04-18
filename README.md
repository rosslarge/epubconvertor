# ePub Converter

Converts ePub books to Markdown. Each chapter becomes its own `.md` file and images are extracted into an `images/` subfolder with relative references in the Markdown.

## Usage

### Docker (no dependencies required)

```bash
docker build -t epub-converter .
docker run --rm -v "$(pwd)":/data epub-converter my-book.epub
```

Output is written to `./output/<book-title>/` in your current directory.

```bash
# Custom output directory
docker run --rm -v "$(pwd)":/data epub-converter my-book.epub --output ./my-output

# Export images as JPEG
docker run --rm -v "$(pwd)":/data epub-converter my-book.epub --image-format jpg
```

### Local install

Requires Python 3.9+.

```bash
git clone <repo-url>
cd ePubConvertor
bash install.sh
source .venv/bin/activate
epub-convert path/to/book.epub
```

### Options

| Flag | Default | Description |
|---|---|---|
| `--output`, `-o` | `./output` | Directory to write converted files into |
| `--image-format` | `png` | Image format for extracted images (`png` or `jpg`) |

## Output structure

```
output/
  my-book-title/
    chapter-01-introduction.md
    chapter-02-chapter-1.md
    ...
    images/
      cover.png
      figure-1.png
```

Images are referenced in each `.md` file using relative paths, e.g. `![](images/cover.png)`, so the folder can be opened directly in any Markdown editor or static site generator.
