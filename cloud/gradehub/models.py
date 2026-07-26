from django.conf import settings
from django.db import models


class GradeHubProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)


class Course(models.Model):
    profile = models.ForeignKey(
        GradeHubProfile,
        on_delete=models.CASCADE,
        related_name="courses",
        null=True,
        blank=True,
    )
    school = models.CharField(max_length=255)
    academic_year = models.SmallIntegerField()
    professor = models.CharField(max_length=255)
    subject = models.CharField(max_length=255)
    grade = models.SmallIntegerField()
    group = models.CharField(max_length=1)


class Student(models.Model):
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="students"
    )
    name = models.CharField(max_length=255)
    active_first_term = models.BooleanField(default=True)
    active_second_term = models.BooleanField(default=True)
    active_third_term = models.BooleanField(default=True)
    notes = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["course", "name"],
                name="%(app_label)s_%(class)s_unique_course_name",
            )
        ]
