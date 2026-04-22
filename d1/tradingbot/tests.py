from django.test import TestCase


class ExampleTestCase(TestCase):
    def test_sample(self):
        self.assertEqual(1 + 1, 2)
