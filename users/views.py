# users/views.py
import secrets
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, ListView

from .forms import UserRegisterForm, UserLoginForm
from .models import User


class UserLoginView(LoginView):
    template_name = 'users/login.html'
    form_class = UserLoginForm


class UserLogoutView(LogoutView):
    pass


class RegisterView(CreateView):
    model = User
    form_class = UserRegisterForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        user = form.save()
        user.is_active = False
        token = secrets.token_hex(16)
        user.token = token
        user.save()

        host = self.request.get_host()
        url = f'http://{host}{reverse("users:email_confirm", args=[token])}'
        send_mail(
            subject='Подтверждение регистрации в MailService',
            message=f'Здравствуйте! Для подтверждения почты перейдите по ссылке:\n{url}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )
        messages.info(self.request, 'Письмо с подтверждением отправлено. Проверьте почту (или консоль).')
        return super().form_valid(form)


def email_verification(request, token):
    user = get_object_or_404(User, token=token)
    user.is_active = True
    user.token = None
    user.save()
    messages.success(request, 'Почта успешно подтверждена! Теперь вы можете войти.')
    return redirect(reverse('users:login'))


class UserListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = User
    template_name = 'users/user_list.html'
    context_object_name = 'users_list'
    permission_required = 'users.can_view_users'


@login_required
@permission_required('users.can_block_users', raise_exception=True)
def toggle_user_active(request, pk):
    target_user = get_object_or_404(User, pk=pk)
    if request.method == 'POST' and not target_user.is_superuser:
        target_user.is_active = not target_user.is_active
        target_user.save(update_fields=['is_active'])
        status_text = 'разблокирован' if target_user.is_active else 'заблокирован'
        messages.info(request, f'Пользователь {target_user.email} {status_text}.')
    return redirect('users:user_list')
