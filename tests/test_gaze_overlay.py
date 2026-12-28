import importlib.util
import tempfile
import unittest
from pathlib import Path

from gazekit.gaze_overlay import draw, preview


@unittest.skipUnless(
    importlib.util.find_spec("PIL") and importlib.util.find_spec("av"), "Video extra"
)
class TestOverlay(unittest.TestCase):
    def test_pixels_and_preview(self):
        import av
        from PIL import Image

        image = Image.new("RGB", (96, 64), "black")
        frame = draw(
            image,
            box=(5, 5, 90, 60),
            polygons=[((10, 20), (70, 20), (70, 35), (10, 35))],
            gaze=(40, 25),
        )
        self.assertEqual(image.getpixel((40, 25)), (0, 0, 0))
        self.assertEqual(frame.getpixel((40, 25)), (255, 85, 67))
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "in.mp4"
            dest = Path(tmp) / "out.mp4"
            with av.open(str(source), "w") as out:
                stream = out.add_stream("mpeg4", rate=30)
                stream.codec_context.width, stream.codec_context.height = image.size
                for _ in range(3):
                    for packet in stream.encode(av.VideoFrame.from_image(image)):
                        out.mux(packet)
                for packet in stream.encode():
                    out.mux(packet)
            preview(source, dest, [{"gaze": (40, 25)}] * 3)
            with av.open(str(dest)) as output:
                frames = list(output.decode(video=0))
                self.assertEqual(len(frames), 3)
                self.assertGreater(frames[0].to_image().getpixel((40, 25))[0], 160)
            with self.assertRaises(ValueError):
                preview(source, Path(tmp) / "short.mp4", [{}])
            self.assertFalse((Path(tmp) / "short.mp4").exists())
