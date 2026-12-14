"""
Task 1 - Shared Canvas Module
Author: Feteh Mireille Lareine (UBa23E0235)

Provides a simple pixel canvas using the y-up coordinate convention:
(0, 0) is the bottom-left pixel and y increases upwards.
Pillow is used ONLY to create a blank RGB image, set/read single pixels,
and save the image to disk.
"""

from PIL import Image


class Canvas:
    def __init__(self, width, height, bg_colour=(255, 255, 255)):
        self.width = int(width)
        self.height = int(height)
        self.bg_colour = bg_colour
        self.image = Image.new("RGB", (self.width, self.height), bg_colour)
        self.pixels = self.image.load()

    def set_pixel(self, x, y, colour=(0, 0, 0)):
        """Set pixel (x, y) using integer coordinates with y increasing upwards."""
        ix = int(round(x))
        iy = int(round(y))
        if 0 <= ix < self.width and 0 <= iy < self.height:
            # Flip y for image memory (where row 0 is at the top)
            self.pixels[ix, self.height - 1 - iy] = colour

    def get_pixel(self, x, y):
        """Return the RGB colour at pixel (x, y), or None if out of bounds."""
        ix = int(round(x))
        iy = int(round(y))
        if 0 <= ix < self.width and 0 <= iy < self.height:
            return self.pixels[ix, self.height - 1 - iy]
        return None

    def clear(self, bg_colour=None):
        """Reset all pixels to the background colour."""
        if bg_colour is not None:
            self.bg_colour = bg_colour
        self.image = Image.new("RGB", (self.width, self.height), self.bg_colour)
        self.pixels = self.image.load()

    def save(self, filename):
        """Save the canvas as an image file."""
        self.image.save(filename)
