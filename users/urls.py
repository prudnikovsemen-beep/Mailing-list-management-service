# users/urls.py
from django.contrib.auth.views import (
    PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView,
)
from django.urls import path, reverse_lazy
from .forms import UserPasswordResetForm, UserSetPasswordForm
from .views import (
    UserLoginView, UserLogoutView, RegisterView, email_verification,
    UserListView, toggle_user_active,
)

app_name = 'users'

urlpatterns = [
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    path('register/', RegisterView.as_view(), name='register'),
    path('email-confirm/<str:token>/', email_verification, name='email_confirm'),

    # Управление пользователями для менеджера
    path('list/', UserListView.as_view(), name='user_list'),
    path('toggle-active/<int:pk>/', toggle_user_active, name='toggle_user_active'),

    # Восстановление пароля
    path('password-reset/', PasswordResetView.as_view(
        template_name='users/password_reset_form.html',
        form_class=UserPasswordResetForm,
        email_template_name='users/password_reset_email.html',
        success_url=reverse_lazy('users:password_reset_done'),
    ), name='password_reset'),
    path('password-reset/done/', PasswordResetDoneView.as_view(
        template_name='users/password_reset_done.html',
    ), name='password_reset_done'),
    path('password-reset/<uidb64>/<token>/', PasswordResetConfirmView.as_view(
        template_name='users/password_reset_confirm.html',
        form_class=UserSetPasswordForm,
        success_url=reverse_lazy('users:password_reset_complete'),
    ), name='password_reset_confirm'),
    path('password-reset/complete/', PasswordResetCompleteView.as_view(
        template_name='users/password_reset_complete.html',
    ), name='password_reset_complete'),
]
