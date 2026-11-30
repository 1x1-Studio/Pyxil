import unittest
from unittest.mock import patch

from pyxil.framework.graphics.graphicsdevice import (
    GL,
    GraphicsDevice,
    PresentationParameters,
    Viewport,
    glfw,
)


class TestGraphicsDevice(unittest.TestCase):
    def setUp(self):
        GraphicsDevice._glfw_users = 0
        self.patches = [
            patch.object(glfw, "init", return_value=True),
            patch.object(glfw, "terminate"),
            patch.object(glfw, "window_hint"),
            patch.object(glfw, "create_window", return_value=object()),
            patch.object(glfw, "make_context_current"),
            patch.object(glfw, "swap_interval"),
            patch.object(glfw, "get_framebuffer_size", return_value=(640, 480)),
            patch.object(glfw, "set_framebuffer_size_callback"),
            patch.object(glfw, "destroy_window"),
            patch.object(glfw, "swap_buffers"),
            patch.object(glfw, "poll_events"),
            patch.object(glfw, "window_should_close", return_value=False),
            patch.object(glfw, "set_window_should_close"),
            patch.object(GL, "glViewport"),
            patch.object(GL, "glClearColor"),
            patch.object(GL, "glClear"),
        ]
        self.mocks = [mock.start() for mock in self.patches]
        self.addCleanup(self._stop_patches)

    def _stop_patches(self):
        for mocked in reversed(self.patches):
            mocked.stop()
        GraphicsDevice._glfw_users = 0

    def test_initializes_context_and_viewport(self):
        device = GraphicsDevice()

        self.assertEqual(device.viewport, Viewport(0, 0, 640, 480))
        self.assertEqual(device.presentation_parameters.back_buffer_width, 640)
        glfw.init.assert_called_once_with()
        GL.glViewport.assert_called_with(0, 0, 640, 480)

        device.close()

    def test_clear_and_present_use_current_context(self):
        device = GraphicsDevice()

        device.clear((0.25, 0.5, 0.75, 1.0))
        device.present()
        device.process_events()

        GL.glClearColor.assert_called_with(0.25, 0.5, 0.75, 1.0)
        GL.glClear.assert_called_once_with(
            GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT | GL.GL_STENCIL_BUFFER_BIT
        )
        glfw.swap_buffers.assert_called_once_with(device.window)
        glfw.poll_events.assert_called_once_with()
        device.close()

    def test_close_releases_window_and_is_idempotent(self):
        device = GraphicsDevice()

        device.close()
        device.close()

        self.assertTrue(device.is_closed)
        glfw.destroy_window.assert_called_once()
        glfw.terminate.assert_called_once_with()

    def test_glfw_stays_initialized_until_last_device_closes(self):
        glfw.create_window.side_effect = [object(), object()]
        first_device = GraphicsDevice()
        second_device = GraphicsDevice()

        first_device.close()

        glfw.init.assert_called_once_with()
        glfw.terminate.assert_not_called()
        second_device.close()
        glfw.terminate.assert_called_once_with()

    def test_minimized_framebuffer_can_have_zero_dimensions(self):
        device = GraphicsDevice()

        device._on_framebuffer_size(device.window, 0, 0)

        self.assertEqual(device.viewport, Viewport(0, 0, 0, 0))
        self.assertEqual(device.presentation_parameters.back_buffer_width, 640)
        device.close()

    def test_invalid_configuration_and_clear_color_are_rejected(self):
        with self.assertRaises(ValueError):
            PresentationParameters(back_buffer_width=0)

        device = GraphicsDevice()
        with self.assertRaises(ValueError):
            device.clear_color = (0.0, 0.0, 1.1, 1.0)
        with self.assertRaises(TypeError):
            device.clear_color = (0.0, 0.0, 0.0)
        device.close()

    def test_failed_window_creation_releases_glfw(self):
        glfw.create_window.return_value = None

        with self.assertRaises(RuntimeError):
            GraphicsDevice()

        glfw.terminate.assert_called_once_with()
        self.assertEqual(GraphicsDevice._glfw_users, 0)


if __name__ == "__main__":
    unittest.main()
