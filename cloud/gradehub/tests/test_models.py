from django.db.utils import IntegrityError
from django.test import TestCase
from model_bakery import baker


class StudentTestCase(TestCase):
    def setUp(self):
        self.recipe = "gradehub.tests.student"

    def test_unique_constraint_course_and_name(self):
        student = baker.make_recipe(self.recipe)
        with self.assertRaises(IntegrityError):
            baker.make_recipe(self.recipe, course=student.course, name=student.name)
