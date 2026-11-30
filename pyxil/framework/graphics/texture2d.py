"""Pillow-backed OpenGL texture resource."""

from typing import Any

import glfw
from OpenGL import GL
from PIL import Image as PILImage

from pyxil.framework.graphics.graphicsdevice import GraphicsDevice


class Texture2D:
    """Uploads a Pillow image to an OpenGL texture owned by a graphics device."""

    def __init__(self, graphics_device: GraphicsDevice, image: PILImage.Image):
        if not isinstance(graphics_device, GraphicsDevice):
            raise TypeError("graphics_device must be a GraphicsDevice instance")
        if not isinstance(image, PILImage.Image):
            raise TypeError("image must be a PIL.Image.Image instance")
        if graphics_device.is_closed:
            raise RuntimeError("GraphicsDevice is closed")

        self._graphics_device = graphics_device
        self._width = image.width
        self._height = image.height
        self._texture_id = None
        self._disposed = False

        glfw.make_context_current(graphics_device.window)
        texture_id = int(GL.glGenTextures(1))
        if texture_id == 0:
            raise RuntimeError("OpenGL could not allocate a texture")

        try:
            rgba_image = image.convert("RGBA")
            GL.glBindTexture(GL.GL_TEXTURE_2D, texture_id)
            GL.glTexParameteri(
                GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MIN_FILTER, GL.GL_LINEAR
            )
            GL.glTexParameteri(
                GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MAG_FILTER, GL.GL_LINEAR
            )
            GL.glTexParameteri(
                GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_S, GL.GL_CLAMP_TO_EDGE
            )
            GL.glTexParameteri(
                GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_T, GL.GL_CLAMP_TO_EDGE
            )
            previous_alignment = int(GL.glGetIntegerv(GL.GL_UNPACK_ALIGNMENT))
            try:
                GL.glPixelStorei(GL.GL_UNPACK_ALIGNMENT, 1)
                GL.glTexImage2D(
                    GL.GL_TEXTURE_2D,
                    0,
                    GL.GL_RGBA,
                    rgba_image.width,
                    rgba_image.height,
                    0,
                    GL.GL_RGBA,
                    GL.GL_UNSIGNED_BYTE,
                    rgba_image.tobytes(),
                )
            finally:
                GL.glPixelStorei(GL.GL_UNPACK_ALIGNMENT, previous_alignment)
        except Exception:
            GL.glDeleteTextures([texture_id])
            raise

        self._texture_id = texture_id

    @classmethod
    def from_file(cls, graphics_device: GraphicsDevice, path: Any):
        """Load an image file with Pillow and create its OpenGL texture."""
        with PILImage.open(path) as image:
            return cls(graphics_device, image)

    @property
    def graphics_device(self):
        """The device whose OpenGL context owns this texture."""
        return self._graphics_device

    @property
    def width(self):
        """Texture width in pixels."""
        return self._width

    @property
    def height(self):
        """Texture height in pixels."""
        return self._height

    @property
    def is_disposed(self):
        """Whether the OpenGL texture has been released."""
        return self._disposed

    def _ensure_open(self):
        if self._disposed:
            raise RuntimeError("Texture2D is disposed")
        if self._graphics_device.is_closed:
            raise RuntimeError("GraphicsDevice is closed")

    def bind(self):
        """Bind this texture to the current OpenGL context."""
        self._ensure_open()
        glfw.make_context_current(self._graphics_device.window)
        GL.glBindTexture(GL.GL_TEXTURE_2D, self._texture_id)

    def close(self):
        """Release the OpenGL texture; safe to call more than once."""
        if self._disposed:
            return
        if not self._graphics_device.is_closed:
            glfw.make_context_current(self._graphics_device.window)
            GL.glDeleteTextures([self._texture_id])
        self._texture_id = None
        self._disposed = True

    def __enter__(self):
        self._ensure_open()
        return self

    def __exit__(self, exception_type, exception, traceback):
        self.close()
        return False


__all__ = ["Texture2D"]
