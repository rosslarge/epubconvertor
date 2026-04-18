import sys

import click

from .converter import convert_epub


@click.command()
@click.argument("input_epub", type=click.Path(exists=True, dir_okay=False))
@click.option("--output", "-o", default="./output", show_default=True,
              help="Directory to write converted files into.")
@click.option("--image-format", type=click.Choice(["png", "jpg"]), default="png",
              show_default=True, help="Output format for extracted images.")
def main(input_epub: str, output: str, image_format: str) -> None:
    """Convert an ePub file to Markdown with extracted images."""
    click.echo(f"Converting: {input_epub}")

    try:
        book_dir, chapters = convert_epub(input_epub, output, image_format=image_format)
    except Exception as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)

    for filename, num in chapters:
        click.echo(f"  [{num:02d}] {filename}")

    images_dir = book_dir / "images"
    image_count = len(list(images_dir.glob("*"))) if images_dir.exists() else 0

    click.echo(f"\nDone: {len(chapters)} chapter(s), {image_count} image(s) → {book_dir.resolve()}")
