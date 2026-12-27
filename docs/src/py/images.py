"""
Only load images when they are needed.

There are light and dark versions of many images, and lazy loading keeps the hidden ones from being downloaded.
Sizes are included so that content doesn't move when images load, and links to a section end up in the right place.
"""
import struct
from pathlib import Path
from urllib.parse import unquote, urlsplit
from markdown import Extension
from markdown.treeprocessors import Treeprocessor

IMAGES = Path(__file__).parents[1] / 'markdown' / 'images'


def png_size(path):
    """Get the width and height of a PNG."""

    with path.open('rb') as f:
        header = f.read(24)
    return struct.unpack('>II', header[16:24]) if header.startswith(b'\x89PNG\r\n\x1a\n') else None


class LazyImages(Treeprocessor):
    """Add lazy loading, and the size, to images."""

    def run(self, root):
        """Handle all images of a page."""

        for img in root.iter('img'):
            _, found, name = unquote(urlsplit(img.get('src', '')).path).rpartition('images/')
            path = IMAGES / name
            size = png_size(path) if found and path.is_file() else None
            if size:
                img.set('loading', 'lazy')
                img.set('width', str(size[0]))
                img.set('height', str(size[1]))


class LazyImagesExtension(Extension):
    """Lazy images extension."""

    def extendMarkdown(self, md):  # noqa: N802
        """Extend Markdown."""

        md.treeprocessors.register(LazyImages(md), 'lazy-images', 1)


def makeExtension(**kwargs):  # noqa: N802
    """Return extension."""

    return LazyImagesExtension(**kwargs)
