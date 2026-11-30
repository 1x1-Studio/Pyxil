import unittest

import pyxil


class TestVectorMethods(unittest.TestCase):

    def test_instance_vector(self):
        position = pyxil.framework.Vector2(32, 10)

        self.assertEqual(position.x, 32)
        self.assertEqual(position.y, 10)
