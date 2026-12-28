from PIL import Image

from gazekit.gaze_overlay import draw

image = Image.new("RGB", (100, 100), "black")
result = draw(image, box=(10, 10, 90, 90), gaze=(50, 40))
assert result.getpixel((50, 40)) == (255, 85, 67)
assert image.getpixel((50, 40)) == (0, 0, 0)
print(result.size)
