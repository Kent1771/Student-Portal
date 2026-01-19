from django.urls import path
from django.views.generic import RedirectView
from .views import (
    AboutPageView, BlogListView,
    BlogDetailview, BlogCreateView, BlogUpdateView, BlogDeleteView,
    register_view, login_view, logout_view, student_dashboard, student_courses, student_schedule,
    admin_dashboard, admin_student_detail
)

urlpatterns = [
    path('', RedirectView.as_view(url='/login/', permanent=False), name='home'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register_view, name='register'),
    path('dashboard/', student_dashboard, name='student_dashboard'),
    path('my-courses/', student_courses, name='student_courses'),
    path('my-schedule/', student_schedule, name='student_schedule'),
    path('dashboard/admin/', admin_dashboard, name='admin_dashboard'),
    path('dashboard/admin/student/<int:student_id>/', admin_student_detail, name='admin_student_detail'),
    path('about/', AboutPageView.as_view(), name='about'),
    path('blog/', BlogListView.as_view(), name='blog'),
    path('blog/<int:pk>/', BlogDetailview.as_view(), name='blog_detail'),
    path('blog/create/', BlogCreateView.as_view(), name='blog_create'),
    path('blog/<int:pk>/edit/', BlogUpdateView.as_view(), name='blog_update'),
    path('blog/<int:pk>/delete/', BlogDeleteView.as_view(), name='blog_delete'),
]