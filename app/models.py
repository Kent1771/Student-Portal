from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User


class Post(models.Model):
    title = models.CharField(max_length=100)
    author = models.ForeignKey("auth.user", on_delete=models.CASCADE)
    body = models.TextField()

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blog_detail", kwargs={"pk": self.pk})


class StudentProfile(models.Model):
    YEAR_CHOICES = [
        ('1st', '1st Year'),
        ('2nd', '2nd Year'),
        ('3rd', '3rd Year'),
        ('4th', '4th Year'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=20, unique=True)
    program = models.CharField(max_length=200, default='IT Information Technology')
    year_level = models.CharField(max_length=10, choices=YEAR_CHOICES, default='2nd')
    gpa = models.DecimalField(max_digits=3, decimal_places=2, default=1.00)
    enrolled_units = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.student_id}"


class Course(models.Model):
    SEMESTER_CHOICES = [
        ('1st', '1st Semester'),
        ('2nd', '2nd Semester'),
        ('Summer', 'Summer'),
    ]

    course_code = models.CharField(max_length=20, unique=True)
    course_name = models.CharField(max_length=200)
    units = models.IntegerField(default=3)
    semester = models.CharField(max_length=10, choices=SEMESTER_CHOICES)
    year_level = models.CharField(max_length=10)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.course_code} - {self.course_name}"

    class Meta:
        ordering = ['course_code']


class Enrollment(models.Model):
    STATUS_CHOICES = [
        ('enrolled', 'Enrolled'),
        ('dropped', 'Dropped'),
        ('completed', 'Completed'),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    semester = models.CharField(max_length=10)
    school_year = models.CharField(max_length=20)  # e.g., "2024-2025"
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='enrolled')
    enrolled_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['student', 'course', 'semester', 'school_year']
        ordering = ['-school_year', 'course__course_code']

    def __str__(self):
        return f"{self.student.student_id} - {self.course.course_code}"


class Schedule(models.Model):
    DAY_CHOICES = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    ]

    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='schedules')
    day = models.CharField(max_length=10, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=50)
    instructor = models.CharField(max_length=200)

    class Meta:
        ordering = ['day', 'start_time']

    def __str__(self):
        return f"{self.enrollment.course.course_code} - {self.day} {self.start_time}-{self.end_time}"

    def get_time_display(self):
        return f"{self.start_time.strftime('%I:%M %p')} - {self.end_time.strftime('%I:%M %p')}"


class Grade(models.Model):
    enrollment = models.OneToOneField(Enrollment, on_delete=models.CASCADE, related_name='grade')
    midterm_grade = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    final_grade = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    remarks = models.CharField(max_length=50, blank=True)  # e.g., "Passed", "Failed", "INC"

    def __str__(self):
        return f"{self.enrollment.student.student_id} - {self.enrollment.course.course_code}: {self.final_grade}"

    @property
    def is_passed(self):
        if self.final_grade:
            return self.final_grade <= 3.0
        return False