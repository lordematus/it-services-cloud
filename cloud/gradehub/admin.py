from django.contrib import admin

from gradehub.models import Course, Student


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    class StudentInline(admin.TabularInline):
        model = Student
        extra = 1

    list_display = ("school", "academic_year", "professor", "subject", "grade", "group")
    search_fields = ("school", "professor", "subject")
    inlines = (StudentInline,)
