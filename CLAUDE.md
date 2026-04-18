# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

---

# Project: ePub → Markdown Converter

## Setup

```bash
bash install.sh          # creates .venv/, installs all deps + the package
source .venv/bin/activate
```

Requires Python 3.9+. The package installs as an editable install so source changes take effect immediately.

## Running the tool

```bash
epub-convert path/to/book.epub                        # output to ./output/
epub-convert path/to/book.epub --output ./my-dir
epub-convert path/to/book.epub --image-format jpg     # JPEG instead of PNG
```

## Architecture

Three-layer pipeline:

1. **`epub_converter/image_handler.py`** — extracts images from the ePub manifest, writes them to `<book-dir>/images/`, returns a `dict[epub_href → relative_path]`. Native PNG/JPG/GIF are written as-is; other formats are converted via Pillow.

2. **`epub_converter/converter.py`** — opens the ePub via `ebooklib`, calls `extract_images`, iterates the spine in order. For each document: parses HTML with BeautifulSoup/lxml, rewrites `<img src>` via the href map, converts to Markdown via `markdownify`, writes `chapter-{n:02d}-{slug}.md`. Returns `(book_dir, [(filename, chapter_num)])`.

3. **`epub_converter/cli.py`** — Click wrapper. Flags: `--output` (default `./output`), `--image-format [png|jpg]` (default `png`).

Output layout per conversion:
```
<output>/<book-slug>/
  chapter-01-<slug>.md
  chapter-02-<slug>.md
  images/
    cover.png
    figure-1.png
```
