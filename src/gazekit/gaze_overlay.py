"""Qualitative frame overlays. Pixels are never used as analysis inputs."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from contextlib import contextmanager
from pathlib import Path


def draw(image, *, box=None, polygons=(), gaze=None):
    """Return an RGB Pillow copy with a face box, AOI outlines and a gaze dot."""
    from PIL import ImageDraw

    image = image.convert("RGB")
    ink = ImageDraw.Draw(image)
    if box is not None:
        ink.rectangle(tuple(box), outline="#62c9ff", width=2)
    palette = ("#4bf0a0", "#ffcc44", "#b591ff", "#00c7d9")
    for i, polygon in enumerate(polygons):
        ink.polygon(
            [tuple(p) for p in polygon], outline=palette[i % len(palette)], width=2
        )
    if gaze is not None:
        x, y = gaze
        ink.ellipse(
            (x - 5, y - 5, x + 5, y + 5), fill="#ff5543", outline="white", width=1
        )
    return image


@contextmanager
def _new_video(path: Path):
    file = path.open("xb")
    try:
        with file:
            yield file
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def preview(
    source: str | Path, output: str | Path, annotations: Iterable[Mapping]
) -> None:
    """Draw exactly one annotation per decoded frame. Silent constant-rate preview."""
    import av

    annotations = iter(annotations)
    with (
        av.open(str(source)) as src,
        _new_video(Path(output)) as dest,
        av.open(dest, "w", format="mp4") as dst,
    ):
        stream = src.streams.video[0]
        video = dst.add_stream("mpeg4", rate=stream.average_rate or 30)
        video.codec_context.width = stream.codec_context.width
        video.codec_context.height = stream.codec_context.height
        video.codec_context.pix_fmt = "yuv420p"
        for frame in src.decode(stream):
            row = next(annotations, None)
            if row is None:
                raise ValueError("Missing frame annotation")
            rendered = av.VideoFrame.from_image(draw(frame.to_image(), **row))
            for packet in video.encode(rendered):
                dst.mux(packet)
        if any(True for _ in annotations):
            raise ValueError("Extra frame annotations")
        for packet in video.encode():
            dst.mux(packet)
