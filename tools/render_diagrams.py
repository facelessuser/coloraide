"""
Draw the diagrams of the documentation with ColorAide Explorer.

Every scene in `docs/scenes`, and in the folders in it, is drawn for the dark and the light theme. Folders only keep
scenes organized, while all images end up in the same place. Images are not kept in the repository, they are drawn when
the documentation is built.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENES = ROOT / 'docs' / 'scenes'
OUTPUT = ROOT / 'docs' / 'src' / 'markdown' / 'images' / 'diagrams'

# Themes and what is added to the name of their images
THEMES = {'dark': '', 'light': '-light'}

# Small images with simple shapes, which are a lot faster to draw
DRAFT = ['--set', 'detail=draft', '--set', 'scale=0.25']


def is_outdated(scene, suffix):
    """Check whether the image of a scene is missing or older than the scene."""

    image = OUTPUT / f'{scene.stem}{suffix}.png'
    return not image.exists() or image.stat().st_mtime < scene.stat().st_mtime


def main():
    """Main."""

    parser = argparse.ArgumentParser(prog='render_diagrams', description='Draw the diagrams of the documentation.')
    parser.add_argument('--draft', '-d', action='store_true', help='Draw small images of low quality, but faster.')
    parser.add_argument(
        '--changed', '-c', action='store_true', help='Only draw images that are missing or older than their scene.'
    )
    args = parser.parse_args()

    found = sorted(SCENES.rglob('*.json'))
    names = [s.stem for s in found]
    repeated = sorted({n for n in names if names.count(n) > 1})
    if repeated:
        # One would replace the image of the other
        print(f"Scenes need different names, even in different folders: {', '.join(repeated)}")
        return 1

    # With only one scene, a folder that doesn't exist would be taken for the name of an image
    OUTPUT.mkdir(parents=True, exist_ok=True)

    # Draw both themes at the same time
    processes = []
    for theme, suffix in THEMES.items():
        scenes = [s for s in found if not args.changed or is_outdated(s, suffix)]
        print(f'Drawing {len(scenes)} diagrams for the {theme} theme', flush=True)
        if scenes:
            # Running this as a module from the root ensures the local version of ColorAide is used
            processes.append(
                subprocess.Popen(
                    [
                        sys.executable, '-m', 'coloraide_explorer', 'render', *map(str, scenes),
                        '--output', str(OUTPUT), '--theme', theme, f'--suffix={suffix}', *(DRAFT if args.draft else [])
                    ],
                    cwd=ROOT,
                    stdout=subprocess.DEVNULL
                )
            )

    # Wait on both, even if the first one fails
    codes = [p.wait() for p in processes]
    failed = any(codes)
    print('FAILED :(' if failed else 'SUCCESS :)')
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
