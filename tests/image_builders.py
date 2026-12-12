from pathlib import Path

from PIL import Image


def save_checkerboard(path: Path, *, size: int = 64, block: int = 8) -> Path:
    image = Image.new("L", (size, size))
    pixels = image.load()
    for x_index in range(size):
        for y_index in range(size):
            column = x_index // block
            row = y_index // block
            if (column + row) % 2 == 0:
                shade = 255
            else:
                shade = 0
            pixels[x_index, y_index] = shade
    image.save(path)
    return path


def save_flat_with_stripe(path: Path, *, size: int = 64) -> Path:
    image = Image.new("L", (size, size))
    pixels = image.load()
    stripe_start = size // 3
    stripe_width = max(size // 10, 1)
    stripe_end = stripe_start + stripe_width
    for x_index in range(size):
        if stripe_start <= x_index < stripe_end:
            shade = 255
        else:
            shade = 30
        for y_index in range(size):
            pixels[x_index, y_index] = shade
    image.save(path)
    return path


def save_truncated_jpeg(path: Path) -> Path:
    Image.new("RGB", (32, 32), (20, 40, 60)).save(path, format="JPEG")
    whole = path.read_bytes()
    path.write_bytes(whole[:-8])
    return path


def save_cropped_resize(
    source: Path,
    destination: Path,
    *,
    margin_x: int = 0,
    margin_y: int = 0,
) -> Path:
    with Image.open(source) as image:
        width, height = image.size
        box = (margin_x, margin_y, width - margin_x, height - margin_y)
        cropped = image.crop(box).resize((width, height))
        cropped.save(destination)
    return destination


def save_resized_copy(source: Path, destination: Path, *, size: int) -> Path:
    with Image.open(source) as image:
        resized = image.resize((size, size))
        resized.save(destination)
    return destination
