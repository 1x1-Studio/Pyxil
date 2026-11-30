"""OpenGL graphics device and its presentation configuration."""

import math
import threading
import glfw

from dataclasses import dataclass, replace
from typing import Optional

from OpenGL import GL


@dataclass(frozen=True)
class PresentationParameters:
    """Configuration used to create a graphics device window."""

    back_buffer_width: int = 800
    back_buffer_height: int = 600
    window_title: str = "Pyxil"
    visible: bool = True
    resizable: bool = True
    vertical_sync: bool = True

    def __post_init__(self):
        if type(self.back_buffer_width) is not int or self.back_buffer_width <= 0:
            raise ValueError("back_buffer_width must be a positive integer")
        if type(self.back_buffer_height) is not int or self.back_buffer_height <= 0:
            raise ValueError("back_buffer_height must be a positive integer")
        if not isinstance(self.window_title, str):
            raise TypeError("window_title must be a string")
        for name in ("visible", "resizable", "vertical_sync"):
            if type(getattr(self, name)) is not bool:
                raise TypeError("{} must be a bool".format(name))


@dataclass(frozen=True)
class Viewport:
    """Pixel rectangle used by OpenGL when rendering to the back buffer."""

    x: int
    y: int
    width: int
    height: int

    def __post_init__(self):
        for name in ("x", "y", "width", "height"):
            if type(getattr(self, name)) is not int:
                raise TypeError("{} must be an integer".format(name))
        if self.x < 0 or self.y < 0:
            raise ValueError("viewport coordinates cannot be negative")
        if self.width < 0 or self.height < 0:
            raise ValueError("viewport dimensions cannot be negative")


class GraphicsDevice(object):
    """Owns a GLFW window and the OpenGL context used to render a game."""

    _glfw_lock = threading.RLock()
    _glfw_users = 0

    def __init__(
        self,
        presentation_parameters: Optional[PresentationParameters] = None
    ):
        if presentation_parameters is None:
            presentation_parameters = PresentationParameters()
        elif not isinstance(presentation_parameters, PresentationParameters):
            raise TypeError(
                "presentation_parameters must be a PresentationParameters instance"
            )

        self._presentation_parameters = presentation_parameters
        self._window = None
        self._closed = False
        self._glfw_acquired = False
        self._clear_color = (0.0, 0.0, 0.0, 1.0)
        self._viewport = Viewport(
            0,
            0,
            presentation_parameters.back_buffer_width,
            presentation_parameters.back_buffer_height,
        )

        self._acquire_glfw()
        self._glfw_acquired = True
        try:
            glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 2)
            glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)
            glfw.window_hint(
                glfw.VISIBLE,
                glfw.TRUE if presentation_parameters.visible else glfw.FALSE,
            )
            glfw.window_hint(
                glfw.RESIZABLE,
                glfw.TRUE if presentation_parameters.resizable else glfw.FALSE,
            )
            self._window = glfw.create_window(
                presentation_parameters.back_buffer_width,
                presentation_parameters.back_buffer_height,
                presentation_parameters.window_title,
                None,
                None,
            )
            if self._window is None:
                raise RuntimeError("GLFW could not create the graphics window")

            glfw.make_context_current(self._window)
            glfw.swap_interval(1 if presentation_parameters.vertical_sync else 0)
            framebuffer_width, framebuffer_height = glfw.get_framebuffer_size(
                self._window
            )
            self._viewport = Viewport(0, 0, framebuffer_width, framebuffer_height)
            if framebuffer_width > 0 and framebuffer_height > 0:
                self._presentation_parameters = replace(
                    presentation_parameters,
                    back_buffer_width=framebuffer_width,
                    back_buffer_height=framebuffer_height,
                )
            GL.glViewport(0, 0, framebuffer_width, framebuffer_height)
            glfw.set_framebuffer_size_callback(
                self._window, self._on_framebuffer_size
            )
        except Exception:
            try:
                if self._window is not None:
                    glfw.destroy_window(self._window)
                    self._window = None
            finally:
                self._closed = True
                self._release_glfw()
            raise

    @classmethod
    def _acquire_glfw(cls):
        with cls._glfw_lock:
            if cls._glfw_users == 0 and not glfw.init():
                raise RuntimeError("GLFW initialization failed")
            cls._glfw_users += 1

    @classmethod
    def _release_glfw(cls):
        with cls._glfw_lock:
            cls._glfw_users -= 1
            if cls._glfw_users == 0:
                glfw.terminate()

    def _ensure_open(self):
        if self._closed:
            raise RuntimeError("GraphicsDevice is closed")

    @property
    def window(self):
        """Return the GLFW window handle owned by this device."""
        self._ensure_open()
        return self._window

    @property
    def presentation_parameters(self):
        """Return the configuration used to create this device."""
        return self._presentation_parameters

    @property
    def viewport(self):
        """Get or set the active rendering area in framebuffer pixels."""
        return self._viewport

    @viewport.setter
    def viewport(self, value):
        self._ensure_open()
        if not isinstance(value, Viewport):
            raise TypeError("viewport must be a Viewport instance")
        self._viewport = value
        glfw.make_context_current(self._window)
        GL.glViewport(value.x, value.y, value.width, value.height)

    @property
    def clear_color(self):
        """Get or set the RGBA color used by :meth:`clear`."""
        return self._clear_color

    @clear_color.setter
    def clear_color(self, value):
        if not isinstance(value, (tuple, list)) or len(value) != 4:
            raise TypeError("clear_color must contain four numeric components")
        color = []
        for component in value:
            if isinstance(component, bool) or not isinstance(component, (int, float)):
                raise TypeError("clear_color components must be numeric")
            component = float(component)
            if not math.isfinite(component) or not 0.0 <= component <= 1.0:
                raise ValueError("clear_color components must be between 0.0 and 1.0")
            color.append(component)
        self._clear_color = tuple(color)

    @property
    def is_closed(self):
        """Whether the device has released its window and OpenGL context."""
        return self._closed

    @property
    def should_close(self):
        """Whether the user or application has requested that the window close."""
        self._ensure_open()
        return glfw.window_should_close(self._window)

    def clear(self, color=None):
        """Clear the color, depth, and stencil buffers for the current frame."""
        self._ensure_open()
        if color is not None:
            self.clear_color = color
        glfw.make_context_current(self._window)
        GL.glClearColor(*self._clear_color)
        GL.glClear(
            GL.GL_COLOR_BUFFER_BIT
            | GL.GL_DEPTH_BUFFER_BIT
            | GL.GL_STENCIL_BUFFER_BIT
        )

    def present(self):
        """Display the rendered back buffer."""
        self._ensure_open()
        glfw.make_context_current(self._window)
        glfw.swap_buffers(self._window)

    def process_events(self):
        """Process pending window-system events."""
        self._ensure_open()
        glfw.poll_events()

    def request_close(self):
        """Request that the graphics window close."""
        self._ensure_open()
        glfw.set_window_should_close(self._window, glfw.TRUE)

    def _on_framebuffer_size(self, window, width, height):
        if self._closed:
            return
        self._viewport = Viewport(0, 0, width, height)
        glfw.make_context_current(window)
        GL.glViewport(0, 0, width, height)
        if width > 0 and height > 0:
            self._presentation_parameters = replace(
                self._presentation_parameters,
                back_buffer_width=width,
                back_buffer_height=height,
            )

    def close(self):
        """Destroy the window and release GLFW when no devices remain."""
        if self._closed:
            return

        window = self._window
        self._window = None
        self._closed = True
        try:
            if window is not None:
                glfw.destroy_window(window)
        finally:
            if self._glfw_acquired:
                self._glfw_acquired = False
                self._release_glfw()

    def __enter__(self):
        self._ensure_open()
        return self

    def __exit__(self, exception_type, exception, traceback):
        self.close()
        return False


__all__ = ["GraphicsDevice", "PresentationParameters", "Viewport"]
