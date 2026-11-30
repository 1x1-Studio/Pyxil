import unittest
from unittest.mock import patch

import glfw
from OpenGL import GL
from PIL import Image

from pyxil.framework.graphics.graphicsdevice import GraphicsDevice, Viewport
from pyxil.framework.graphics.spritebatch import SpriteBatch
from pyxil.framework.vector2 import Vector2


class TestSpriteBatch(unittest.TestCase):
    def setUp(self):
        self.device = object.__new__(GraphicsDevice)
        self.device._window = object()
        self.device._closed = False
        self.device._viewport = Viewport(0, 0, 640, 480)

        self.patches = [
            patch.object(glfw, "make_context_current"),
            patch.object(GL, "glGetIntegerv", side_effect=self._get_integer),
            patch.object(GL, "glPushAttrib"),
            patch.object(GL, "glPopAttrib"),
            patch.object(GL, "glMatrixMode"),
            patch.object(GL, "glPushMatrix"),
            patch.object(GL, "glPopMatrix"),
            patch.object(GL, "glLoadIdentity"),
            patch.object(GL, "glOrtho"),
            patch.object(GL, "glEnable"),
            patch.object(GL, "glDisable"),
            patch.object(GL, "glBlendFunc"),
            patch.object(GL, "glGenTextures", return_value=7),
            patch.object(GL, "glDeleteTextures"),
            patch.object(GL, "glBindTexture"),
            patch.object(GL, "glTexParameteri"),
            patch.object(GL, "glPixelStorei"),
            patch.object(GL, "glTexImage2D"),
            patch.object(GL, "glColor4f"),
            patch.object(GL, "glBegin"),
            patch.object(GL, "glEnd"),
            patch.object(GL, "glTexCoord2f"),
            patch.object(GL, "glVertex2f"),
        ]
        self.mocks = [mock.start() for mock in self.patches]
        self.addCleanup(self._stop_patches)

    @staticmethod
    def _get_integer(parameter):
        if parameter == GL.GL_MATRIX_MODE:
            return GL.GL_MODELVIEW
        if parameter == GL.GL_UNPACK_ALIGNMENT:
            return 4
        raise AssertionError("Unexpected OpenGL integer query")

    def _stop_patches(self):
        for mocked in reversed(self.patches):
            mocked.stop()

    def test_draws_pillow_images_and_filled_rectangles(self):
        batch = SpriteBatch(self.device)
        image = Image.new("RGBA", (8, 6), (255, 0, 0, 255))

        batch.begin()
        batch.draw(image, Vector2(10, 20))
        batch.draw(image, Vector2(30, 40), Vector2(16, 12))
        batch.draw_rectangle(Vector2(50, 60), Vector2(20, 10), (0, 1, 0, 1))
        batch.end()

        GL.glTexImage2D.assert_called_once()
        self.assertEqual(GL.glBegin.call_count, 2)
        self.assertEqual(GL.glVertex2f.call_count, 12)
        GL.glColor4f.assert_any_call(0.0, 1.0, 0.0, 1.0)
        self.assertFalse(batch._begun)

    def test_draw_requires_an_active_batch_and_valid_arguments(self):
        batch = SpriteBatch(self.device)
        image = Image.new("RGBA", (2, 2))

        with self.assertRaises(RuntimeError):
            batch.draw(image, Vector2())

        batch.begin()
        with self.assertRaises(RuntimeError):
            batch.begin()
        with self.assertRaises(TypeError):
            batch.draw(object(), Vector2())
        with self.assertRaises(ValueError):
            batch.draw_rectangle(Vector2(), Vector2(-1, 1))
        batch.end()

    def test_close_releases_cached_textures(self):
        batch = SpriteBatch(self.device)
        batch.begin()
        batch.draw(Image.new("RGBA", (2, 2)), Vector2())
        batch.end()

        batch.close()

        self.assertTrue(batch._closed)
        GL.glDeleteTextures.assert_called_once_with([7])
        with self.assertRaises(RuntimeError):
            batch.begin()

    def test_end_without_begin_is_rejected(self):
        batch = SpriteBatch(self.device)

        with self.assertRaises(RuntimeError):
            batch.end()


if __name__ == "__main__":
    unittest.main()
