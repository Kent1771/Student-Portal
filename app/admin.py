from django.contrib import admin
from .models import Post, StudentProfile, Course, Grade, Schedule, Enrollment

admin.site.register(Post)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'student_id', 'program', 'year_level', 'gpa']
    search_fields = ['student_id', 'user__username', 'user__first_name', 'user__last_name']
    list_filter = ['year_level', 'program']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['course_code', 'course_name', 'units', 'semester', 'year_level']
    search_fields = ['course_code', 'course_name']
    list_filter = ['semester', 'year_level']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'semester', 'school_year', 'status']
    search_fields = ['student__student_id', 'course__course_code']
    list_filter = ['semester', 'school_year', 'status']


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['get_student', 'get_course', 'midterm_grade', 'final_grade', 'remarks']
    search_fields = ['enrollment__student__student_id', 'enrollment__course__course_name']

    def get_student(self, obj):
        return obj.enrollment.student.student_id

    get_student.short_description = 'Student'

    def get_course(self, obj):
        return obj.enrollment.course.course_code

    get_course.short_description = 'Course'


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['get_student', 'get_course', 'day', 'start_time', 'end_time', 'room', 'instructor']
    search_fields = ['enrollment__course__course_name', 'room', 'instructor']
    list_filter = ['day', 'enrollment__student']

    def get_student(self, obj):
        return obj.enrollment.student.student_id

    get_student.short_description = 'Student'

    def get_course(self, obj):
        return obj.enrollment.course.course_code

    get_course.short_description = 'Course'