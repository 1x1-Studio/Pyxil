"""Sprite and rectangle drawing through the OpenGL compatibility pipeline."""

from dataclasses import dataclass
import math
from typing import Dict, List, Optional, Tuple

import glfw
from OpenGL import GL
from PIL import Image as PILImage

from pyxil.framework.graphics.graphicsdevice import GraphicsDevice
from pyxil.framework.vector2 import Vector2


@dataclass(frozen=True)
class _DrawCommand:
    image: Optional[PILImage.Image]
    position: Tuple[float, float]
    size: Tuple[float, float]
    color: Tuple[float, float, float, float]


class SpriteBatch:
    """Queues image and rectangle draws for a :class:`GraphicsDevice`."""

    def __init__(self, graphics_device: GraphicsDevice):
        if not isinstance(graphics_device, GraphicsDevice):
            raise TypeError("graphics_device must be a GraphicsDevice instance")
        self._graphics_device = graphics_device
        self._commands: List[_DrawCommand] = []
        self._textures: Dict[int, Tuple[PILImage.Image, int]] = {}
        self._begun = False
        self._closed = False
        self._renderable = False
        self._saved_matrix_mode = None
        self._attributes_pushed = False
        self._projection_pushed = False
        self._modelview_pushed = False

    def _ensure_open(self):
        if self._closed:
            raise RuntimeError("SpriteBatch is closed")
        if self._graphics_device.is_closed:
            raise RuntimeError("GraphicsDevice is closed")

    def _ensure_begun(self):
        self._ensure_open()
        if not self._begun:
            raise RuntimeError("begin() must be called before drawing")

    @staticmethod
    def _vector_values(value, name):
        if not isinstance(value, Vector2):
            raise TypeError("{} must be a Vector2 instance".format(name))
        components = (value.x, value.y)
        if any(
            isinstance(component, bool)
            or not isinstance(component, (int, float))
            or not math.isfinite(component)
            for component in components
        ):
            raise TypeError("{} coordinates must be finite numbers".format(name))
        return float(value.x), float(value.y)

    @staticmethod
    def _color_value(color):
        if not isinstance(color, (tuple, list)) or len(color) != 4:
            raise TypeError("color must contain four RGBA components")
        values = []
        for component in color:
            if isinstance(component, bool) or not isinstance(component, (int, float)):
                raise TypeError("color components must be numeric")
            component = float(component)
            if not math.isfinite(component) or not 0.0 <= component <= 1.0:
                raise ValueError("color components must be between 0.0 and 1.0")
            values.append(component)
        return tuple(values)

    @staticmethod
    def _validate_size(size):
        width, height = SpriteBatch._vector_values(size, "size")
        if width < 0 or height < 0:
            raise ValueError("size dimensions cannot be negative")
        return width, height

    def begin(self):
        """Begin a batch; queued commands are rendered by :meth:`end`."""
        self._ensure_open()
        if self._begun:
            raise RuntimeError("SpriteBatch.begin() was called more than once")

        glfw.make_context_current(self._graphics_device.window)
        self._commands.clear()
        self._begun = True
        try:
            viewport = self._graphics_device.viewport
            self._saved_matrix_mode = int(GL.glGetIntegerv(GL.GL_MATRIX_MODE))
            GL.glPushAttrib(
                GL.GL_ENABLE_BIT
                | GL.GL_COLOR_BUFFER_BIT
                | GL.GL_TEXTURE_BIT
                | GL.GL_CURRENT_BIT
            )
            self._attributes_pushed = True

            if viewport.width > 0 and viewport.height > 0:
                GL.glMatrixMode(GL.GL_PROJECTION)
                GL.glPushMatrix()
                self._projection_pushed = True
                GL.glLoadIdentity()
                GL.glOrtho(
                    0,
                    viewport.width,
                    viewport.height,
                    0,
                    -1,
                    1,
                )

                GL.glMatrixMode(GL.GL_MODELVIEW)
                GL.glPushMatrix()
                self._modelview_pushed = True
                GL.glLoadIdentity()
                self._renderable = True
            else:
                self._renderable = False
        except Exception:
            try:
                self._restore_gl_state()
            finally:
                self._begun = False
                self._commands.clear()
            raise

    def draw(
        self,
        image: PILImage.Image,
        position: Vector2,
        size: Optional[Vector2] = None,
        color=(1.0, 1.0, 1.0, 1.0),
    ):
        """Queue a Pillow image at ``position``, optionally scaled and tinted."""
        self._ensure_begun()
        if not isinstance(image, PILImage.Image):
            raise TypeError("image must be a PIL.Image.Image instance")
        position_values = self._vector_values(position, "position")
        if size is None:
            size_values = (float(image.width), float(image.height))
        else:
            size_values = self._validate_size(size)
        self._commands.append(
            _DrawCommand(
                image=image,
                position=position_values,
                size=size_values,
                color=self._color_value(color),
            )
        )

    def draw_rectangle(
        self,
        position: Vector2,
        size: Vector2,
        color=(1.0, 1.0, 1.0, 1.0),
    ):
        """Queue a filled rectangle at ``position`` with the specified ``size``."""
        self._ensure_begun()
        self._commands.append(
            _DrawCommand(
                image=None,
                position=self._vector_values(position, "position"),
                size=self._validate_size(size),
                color=self._color_value(color),
            )
        )

    def _texture_for_image(self, image):
        key = id(image)
        cached = self._textures.get(key)
        if cached is not None and cached[0] is image:
            return cached[1]

        texture = int(GL.glGenTextures(1))
        if texture == 0:
            raise RuntimeError("OpenGL could not allocate a texture")

        try:
            rgba_image = image.convert("RGBA")
            GL.glBindTexture(GL.GL_TEXTURE_2D, texture)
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
            GL.glDeleteTextures([texture])
            raise

        self._textures[key] = (image, texture)
        return texture

    @staticmethod
    def _vertices(position, size):
        x, y = position
        width, height = size
        return (
            (x, y, 0.0, 0.0),
            (x + width, y, 1.0, 0.0),
            (x + width, y + height, 1.0, 1.0),
            (x, y + height, 0.0, 1.0),
        )

    def _render_commands(self):
        active_texture = object()
        begin_open = False
        try:
            for command in self._commands:
                texture = (
                    None
                    if command.image is None
                    else self._texture_for_image(command.image)
                )
                if texture != active_texture:
                    if begin_open:
                        begin_open = False
                        GL.glEnd()
                    if texture is None:
                        GL.glDisable(GL.GL_TEXTURE_2D)
                    else:
                        GL.glEnable(GL.GL_TEXTURE_2D)
                        GL.glBindTexture(GL.GL_TEXTURE_2D, texture)
                    GL.glBegin(GL.GL_QUADS)
                    begin_open = True
                    active_texture = texture

                GL.glColor4f(*command.color)
                for x, y, u, v in self._vertices(command.position, command.size):
                    if texture is not None:
                        GL.glTexCoord2f(u, v)
                    GL.glVertex2f(x, y)
        finally:
            if begin_open:
                GL.glEnd()

    def _restore_gl_state(self):
        try:
            if self._modelview_pushed:
                GL.glMatrixMode(GL.GL_MODELVIEW)
                GL.glPopMatrix()
                self._modelview_pushed = False
            if self._projection_pushed:
                GL.glMatrixMode(GL.GL_PROJECTION)
                GL.glPopMatrix()
                self._projection_pushed = False
        finally:
            try:
                if self._attributes_pushed:
                    GL.glPopAttrib()
                    self._attributes_pushed = False
            finally:
                if self._saved_matrix_mode is not None:
                    GL.glMatrixMode(self._saved_matrix_mode)
                    self._saved_matrix_mode = None

    def end(self):
        """Render all queued commands and restore the OpenGL state."""
        self._ensure_begun()
        glfw.make_context_current(self._graphics_device.window)
        try:
            if self._renderable:
                GL.glEnable(GL.GL_BLEND)
                GL.glBlendFunc(GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)
                self._render_commands()
        finally:
            try:
                self._restore_gl_state()
            finally:
                self._commands.clear()
                self._renderable = False
                self._begun = False

    def close(self):
        """Release textures owned by this batch."""
        if self._closed:
            return
        if self._begun:
            raise RuntimeError("end() must be called before closing SpriteBatch")

        if self._graphics_device.is_closed:
            self._textures.clear()
            self._closed = True
            return

        glfw.make_context_current(self._graphics_device.window)
        textures = [texture for _, texture in self._textures.values()]
        if textures:
            GL.glDeleteTextures(textures)
        self._textures.clear()
        self._closed = True


__all__ = ["SpriteBatch"]
