# gaze-overlay

Draw face boxes, AOI polygons and gaze on images or video.

Use draw(image, box=..., polygons=..., gaze=...) to return an annotated copy. For a video call preview(source, output, annotations) with one dictionary per decoded frame. Use an empty dictionary for an unannotated frame.

## Interface

- Import from `gazekit.gaze_overlay`.
- Public names include `draw`, `preview`.
- Inputs include Pillow image or source video path · one annotation mapping per frame with box, polygons and gaze in pixels.
- Returns new RGB image or silent constant-rate MP4.

Visual QA only. The video does not preserve variable frame timing. No automatic gaze-to-frame selection.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_gaze_overlay.py).

```sh
python components/gaze-overlay/example.py
python -m unittest discover -s tests -p "test_gaze_overlay.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/gaze_overlay.py)
