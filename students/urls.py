from django.urls import include, path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path("", views.student_list, name="student_list"),
    path("hello/", views.hello, name="hello"),
    path("add/", views.add_student, name="add_student"),
    path("student/<int:pk>/", views.student_detail, name="student_detail"),
    path("edit/<int:pk>/", views.edit_student, name="edit_student"),
    path("delete/<int:pk>/", views.delete_student, name="delete_student"),

    path("register/", views.register, name="register"),

    path("login/", auth_views.LoginView.as_view(template_name="students/login.html"), name="login"),

    path("logout/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),
    path('add-group/', views.add_group, name='add_group'),
]
