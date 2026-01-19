from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .forms import StudentRegistrationForm
from .models import Student, Enrollment, Schedule, Announcement, Grade


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        password = request.POST.get('password')

        user = authenticate(request, username=student_id, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid student ID or password.')

    return render(request, 'app/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = StudentRegistrationForm()

    return render(request, 'app/register.html', {'form': form})


@login_required
def dashboard_view(request):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('login')

    # Get enrollments
    enrollments = Enrollment.objects.filter(student=student).select_related('course', 'course__professor')

    # Get today's schedule
    today = timezone.now()
    day_name = today.strftime('%a').upper()
    day_mapping = {
        'MON': 'MON', 'TUE': 'TUE', 'WED': 'WED',
        'THU': 'THU', 'FRI': 'FRI', 'SAT': 'SAT', 'SUN': 'SUN'
    }
    current_day = day_mapping.get(day_name, 'MON')

    # Get schedules for enrolled courses
    enrolled_course_ids = enrollments.values_list('course_id', flat=True)
    today_classes = Schedule.objects.filter(
        course_id__in=enrolled_course_ids,
        day=current_day
    ).select_related('course').order_by('start_time')

    # Get grades
    grades = Grade.objects.filter(student=student).select_related('course')

    # Create a dictionary of grades by course
    grade_dict = {grade.course_id: grade.grade for grade in grades}

    # Get announcements
    announcements = Announcement.objects.all()[:5]

    context = {
        'student': student,
        'enrollments': enrollments,
        'today_classes': today_classes,
        'announcements': announcements,
        'grades': grades,
        'grade_dict': grade_dict,
    }

    return render(request, 'app/dashboard.html', context)


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')