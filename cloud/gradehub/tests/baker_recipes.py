from model_bakery.recipe import Recipe, foreign_key

from gradehub.models import Course, Student

course = Recipe(Course)
student = Recipe(Student, course=foreign_key(course))
