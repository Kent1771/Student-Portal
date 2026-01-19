from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Q
from .models import Post, StudentProfile, Course, Enrollment, Schedule, Grade
from django.urls import reverse_lazy


def login_view(request):
    # Redirect if already logged in
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_dashboard')
        elif hasattr(request.user, 'student_profile'):
            return redirect('student_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # Check if user is admin/staff
            if user.is_staff or user.is_superuser:
                return redirect('admin_dashboard')

            # Check if user has student profile
            if hasattr(user, 'student_profile'):
                return redirect('student_dashboard')
            else:
                messages.error(request, 'Student profile not found.')
                logout(request)
                return redirect('login')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'app/login.html')


def logout_view(request):
    logout(request)
    return render(request, 'app/logout.html')


class HomePageView(TemplateView):
    template_name = 'app/login.html'


class AboutPageView(TemplateView):
    template_name = 'app/about.html'


class BlogListView(ListView):
    model = Post
    context_object_name = 'posts'
    template_name = 'app/blog_list.html'


class BlogDetailview(DetailView):
    model = Post
    context_object_name = 'post'
    template_name = 'app/blog_detail.html'


class BlogCreateView(CreateView):
    model = Post
    fields = ['title', 'author', 'body']
    template_name = 'app/blog_create.html'


class BlogUpdateView(UpdateView):
    model = Post
    fields = ['title', 'author', 'body']
    template_name = 'app/blog_update.html'


class BlogDeleteView(DeleteView):
    model = Post
    template_name = 'app/blog_delete.html'
    success_url = reverse_lazy('blog')


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if not username:
            messages.error(request, 'Username is required!')
            return render(request, 'app/register.html')

        if password != password2:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'app/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return render(request, 'app/register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists!')
            return render(request, 'app/register.html')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # Create student profile with auto-generated student ID
        student_count = StudentProfile.objects.count()
        student_id = f"STU{str(student_count + 1).zfill(6)}"

        StudentProfile.objects.create(
            user=user,
            student_id=student_id
        )

        messages.success(request, 'Registration successful! Please login.')
        return redirect('login')

    return render(request, 'app/register.html')


@login_required
def student_dashboard(request):
    """Display student dashboard with courses and schedules"""
    try:
        student_profile = request.user.student_profile

        # Get current enrollments (status = 'enrolled')
        current_enrollments = Enrollment.objects.filter(
            student=student_profile,
            status='enrolled'
        ).select_related('course').prefetch_related('schedules')

        # Get list of courses
        courses = [e.course for e in current_enrollments]

        # Get all schedules
        all_schedules = Schedule.objects.filter(
            enrollment__student=student_profile,
            enrollment__status='enrolled'
        ).select_related('enrollment__course')

        # Calculate total enrolled units
        total_units = sum([e.course.units for e in current_enrollments])

        # Update enrolled units in profile if different
        if student_profile.enrolled_units != total_units:
            student_profile.enrolled_units = total_units
            student_profile.save()

        # Get grades
        grades = Grade.objects.filter(
            enrollment__student=student_profile
        ).select_related('enrollment__course')

        context = {
            'student_profile': student_profile,
            'courses': courses,
            'schedules': all_schedules,
            'enrollments': current_enrollments,
            'grades': grades,
            'total_units': total_units,
        }

        return render(request, 'app/student_dashboard.html', context)

    except StudentProfile.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('login')



@login_required
def admin_dashboard(request):
    """Admin dashboard to view all students"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('student_dashboard')

    query = request.GET.get('q', '')

    students = StudentProfile.objects.select_related('user').all()

    if query:
        students = students.filter(
            Q(student_id__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(user__email__icontains=query) |
            Q(program__icontains=query)
        )

    total_students = StudentProfile.objects.count()
    total_courses = Course.objects.count()

    # Count distinct/active programs
    active_programs = StudentProfile.objects.values('program').distinct().count()

    context = {
        'students': students,
        'query': query,
        'total_students': total_students,
        'total_courses': total_courses,
        'active_programs': active_programs,  # Add this
    }

    return render(request, 'app/admin_dashboard.html', context)


@login_required
def admin_student_detail(request, student_id):
    """Admin view for student details"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('student_dashboard')

    student = get_object_or_404(StudentProfile, id=student_id)

    # Get enrollments and related data
    enrollments = Enrollment.objects.filter(
        student=student,
        status='enrolled'
    ).select_related('course')

    courses = [e.course for e in enrollments]

    # Get schedules
    schedules = Schedule.objects.filter(
        enrollment__student=student,
        enrollment__status='enrolled'
    ).select_related('enrollment__course')

    # Get grades
    grades = Grade.objects.filter(
        enrollment__student=student
    ).select_related('enrollment__course')

    context = {
        'student': student,
        'courses': courses,
        'schedules': schedules,
        'grades': grades,
    }

    return render(request, 'app/admin_student_detail.html', context)


@login_required
def student_courses(request):
    """View all enrolled courses"""
    try:
        student_profile = request.user.student_profile
        enrollments = Enrollment.objects.filter(
            student=student_profile,
            status='enrolled'
        ).select_related('course')

        context = {
            'student': student_profile,
            'enrollments': enrollments,
        }
        return render(request, 'app/student_courses.html', context)
    except StudentProfile.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('login')


@login_required
def student_schedule(request):
    """View class schedule"""
    try:
        student_profile = request.user.student_profile
        enrollments = Enrollment.objects.filter(
            student=student_profile,
            status='enrolled'
        ).select_related('course').prefetch_related('schedules')

        # Organize schedules by day
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
        schedules_by_day = {day: [] for day in days}

        for enrollment in enrollments:
            for schedule in enrollment.schedules.all():
                schedules_by_day[schedule.day].append({
                    'course': enrollment.course,
                    'schedule': schedule
                })

        # Sort by time
        for day in schedules_by_day:
            schedules_by_day[day].sort(key=lambda x: x['schedule'].start_time)

        context = {
            'student': student_profile,
            'schedules_by_day': schedules_by_day,
            'days': days,
        }
        return render(request, 'app/student_schedule.html', context)
    except StudentProfile.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('login')


# ============================================
# ENROLLMENT MANAGEMENT
# ============================================

@login_required
def admin_add_enrollment(request, student_id):
    """Admin adds enrollment for a student"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('student_dashboard')

    student = get_object_or_404(StudentProfile, id=student_id)
    available_courses = Course.objects.all()

    if request.method == 'POST':
        course_id = request.POST.get('course')
        semester = request.POST.get('semester')
        school_year = request.POST.get('school_year')

        course = get_object_or_404(Course, id=course_id)

        # Check if already enrolled
        existing = Enrollment.objects.filter(
            student=student,
            course=course,
            semester=semester,
            school_year=school_year
        ).exists()

        if existing:
            messages.error(request, 'Student is already enrolled in this course for this semester.')
        else:
            Enrollment.objects.create(
                student=student,
                course=course,
                semester=semester,
                school_year=school_year,
                status='enrolled'
            )
            messages.success(request, f'Successfully enrolled {student.user.get_full_name()} in {course.course_name}')
            return redirect('admin_student_detail', student_id=student.id)

    context = {
        'student': student,
        'courses': available_courses,
    }
    return render(request, 'app/admin_add_enrollment.html', context)


@login_required
def admin_edit_enrollment(request, enrollment_id):
    """Admin edits enrollment"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission.')
        return redirect('student_dashboard')

    enrollment = get_object_or_404(Enrollment, id=enrollment_id)

    if request.method == 'POST':
        enrollment.semester = request.POST.get('semester')
        enrollment.school_year = request.POST.get('school_year')
        enrollment.status = request.POST.get('status')
        enrollment.save()

        messages.success(request, 'Enrollment updated successfully!')
        return redirect('admin_student_detail', student_id=enrollment.student.id)

    context = {
        'enrollment': enrollment,
    }
    return render(request, 'app/admin_edit_enrollment.html', context)


@login_required
def admin_delete_enrollment(request, enrollment_id):
    """Admin deletes enrollment"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission.')
        return redirect('student_dashboard')

    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    student_id = enrollment.student.id

    if request.method == 'POST':
        enrollment.delete()
        messages.success(request, 'Enrollment deleted successfully!')
        return redirect('admin_student_detail', student_id=student_id)

    context = {
        'enrollment': enrollment,
    }
    return render(request, 'app/admin_delete_enrollment.html', context)


# ============================================
# SCHEDULE MANAGEMENT
# ============================================

@login_required
def admin_add_schedule(request, enrollment_id):
    """Admin adds schedule for an enrollment"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission.')
        return redirect('student_dashboard')

    enrollment = get_object_or_404(Enrollment, id=enrollment_id)

    if request.method == 'POST':
        day = request.POST.get('day')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        room = request.POST.get('room')
        instructor = request.POST.get('instructor')

        Schedule.objects.create(
            enrollment=enrollment,
            day=day,
            start_time=start_time,
            end_time=end_time,
            room=room,
            instructor=instructor
        )

        messages.success(request, 'Schedule added successfully!')
        return redirect('admin_student_detail', student_id=enrollment.student.id)

    context = {
        'enrollment': enrollment,
    }
    return render(request, 'app/admin_add_schedule.html', context)


@login_required
def admin_edit_schedule(request, schedule_id):
    """Admin edits schedule"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission.')
        return redirect('student_dashboard')

    schedule = get_object_or_404(Schedule, id=schedule_id)

    if request.method == 'POST':
        schedule.day = request.POST.get('day')
        schedule.start_time = request.POST.get('start_time')
        schedule.end_time = request.POST.get('end_time')
        schedule.room = request.POST.get('room')
        schedule.instructor = request.POST.get('instructor')
        schedule.save()

        messages.success(request, 'Schedule updated successfully!')
        return redirect('admin_student_detail', student_id=schedule.enrollment.student.id)

    context = {
        'schedule': schedule,
    }
    return render(request, 'app/admin_edit_schedule.html', context)


@login_required
def admin_delete_schedule(request, schedule_id):
    """Admin deletes schedule"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission.')
        return redirect('student_dashboard')

    schedule = get_object_or_404(Schedule, id=schedule_id)
    student_id = schedule.enrollment.student.id

    if request.method == 'POST':
        schedule.delete()
        messages.success(request, 'Schedule deleted successfully!')
        return redirect('admin_student_detail', student_id=student_id)

    context = {
        'schedule': schedule,
    }
    return render(request, 'app/admin_delete_schedule.html', context)


# ============================================
# GRADE MANAGEMENT
# ============================================

@login_required
def admin_add_grade(request, enrollment_id):
    """Admin adds grade for an enrollment"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission.')
        return redirect('student_dashboard')

    enrollment = get_object_or_404(Enrollment, id=enrollment_id)

    # Check if grade already exists
    if hasattr(enrollment, 'grade'):
        messages.error(request, 'Grade already exists for this enrollment. Use edit instead.')
        return redirect('admin_student_detail', student_id=enrollment.student.id)

    if request.method == 'POST':
        midterm_grade = request.POST.get('midterm_grade') or None
        final_grade = request.POST.get('final_grade') or None
        remarks = request.POST.get('remarks')

        Grade.objects.create(
            enrollment=enrollment,
            midterm_grade=midterm_grade,
            final_grade=final_grade,
            remarks=remarks
        )

        messages.success(request, 'Grade added successfully!')
        return redirect('admin_student_detail', student_id=enrollment.student.id)

    context = {
        'enrollment': enrollment,
    }
    return render(request, 'app/admin_add_grade.html', context)


@login_required
def admin_edit_grade(request, grade_id):
    """Admin edits grade"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission.')
        return redirect('student_dashboard')

    grade = get_object_or_404(Grade, id=grade_id)

    if request.method == 'POST':
        midterm = request.POST.get('midterm_grade')
        final = request.POST.get('final_grade')

        grade.midterm_grade = midterm if midterm else None
        grade.final_grade = final if final else None
        grade.remarks = request.POST.get('remarks')
        grade.save()

        messages.success(request, 'Grade updated successfully!')
        return redirect('admin_student_detail', student_id=grade.enrollment.student.id)

    context = {
        'grade': grade,
    }
    return render(request, 'app/admin_edit_grade.html', context)


@login_required
def admin_delete_grade(request, grade_id):
    """Admin deletes grade"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission.')
        return redirect('student_dashboard')

    grade = get_object_or_404(Grade, id=grade_id)
    student_id = grade.enrollment.student.id

    if request.method == 'POST':
        grade.delete()
        messages.success(request, 'Grade deleted successfully!')
        return redirect('admin_student_detail', student_id=student_id)

    context = {
        'grade': grade,
    }
    return render(request, 'app/admin_delete_grade.html', context)