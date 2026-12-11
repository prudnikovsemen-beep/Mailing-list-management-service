# mailing/views.py
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
)

from .forms import MailingForm
from .models import Client, Message, Mailing, MailingAttempt
from .services import send_mailing


class OwnerFilterMixin:
    """Показывает пользователю только его объекты, а менеджеру — все."""
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.is_superuser or user.has_perm('mailing.can_disable_mailing'):
            return queryset
        return queryset.filter(owner=user)


class OwnerRequiredMixin(UserPassesTestMixin):
    """Разрешает изменение и удаление только владельцу объекта."""
    def test_func(self):
        obj = self.get_object()
        return obj.owner == self.request.user


# --- Главная страница и статистика ---
class HomeView(TemplateView):
    template_name = 'mailing/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()

        # Актуализируем статусы всех рассылок
        all_mailings = Mailing.objects.all()
        for mailing in all_mailings:
            mailing.update_status()

        # Общее количество созданных рассылок
        context['total_mailings'] = all_mailings.count()

        # Количество активных рассылок
        context['active_mailings'] = Mailing.objects.filter(
            start_time__lte=now,
            end_time__gte=now,
            status=Mailing.STATUS_STARTED,
            is_active=True,
        ).count()

        # Количество уникальных получателей
        context['unique_clients'] = Client.objects.count()

        # Статистика по попыткам текущего пользователя (Пункт 8)
        user = self.request.user
        if user.is_authenticated:
            user_attempts = MailingAttempt.objects.filter(mailing__owner=user)
            successful_attempts = user_attempts.filter(status=MailingAttempt.STATUS_SUCCESS)
            context['user_success_attempts'] = successful_attempts.count()
            context['user_failed_attempts'] = user_attempts.filter(status=MailingAttempt.STATUS_FAILED).count()
            context['user_sent_messages'] = successful_attempts.count()

        return context


# --- CRUD для Клиентов ---
class ClientListView(LoginRequiredMixin, OwnerFilterMixin, ListView):
    model = Client


class ClientDetailView(LoginRequiredMixin, OwnerFilterMixin, DetailView):
    model = Client


class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Client
    fields = ('email', 'full_name', 'comment')
    success_url = reverse_lazy('mailing:client_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ClientUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Client
    fields = ('email', 'full_name', 'comment')
    success_url = reverse_lazy('mailing:client_list')


class ClientDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Client
    success_url = reverse_lazy('mailing:client_list')


# --- CRUD для Сообщений ---
class MessageListView(LoginRequiredMixin, OwnerFilterMixin, ListView):
    model = Message


class MessageDetailView(LoginRequiredMixin, OwnerFilterMixin, DetailView):
    model = Message


class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Message
    fields = ('subject', 'body')
    success_url = reverse_lazy('mailing:message_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MessageUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Message
    fields = ('subject', 'body')
    success_url = reverse_lazy('mailing:message_list')


class MessageDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Message
    success_url = reverse_lazy('mailing:message_list')


# --- CRUD для Рассылок ---
class MailingListView(LoginRequiredMixin, OwnerFilterMixin, ListView):
    model = Mailing
    template_name = 'mailing/mailing_list.html'
    context_object_name = 'mailings'

    def get_queryset(self):
        queryset = super().get_queryset()
        for mailing in queryset:
            mailing.update_status()
        return queryset


class MailingDetailView(LoginRequiredMixin, OwnerFilterMixin, DetailView):
    model = Mailing
    template_name = 'mailing/mailing_detail.html'
    context_object_name = 'mailing'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        obj.update_status()
        return obj


class MailingCreateView(LoginRequiredMixin, CreateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing/mailing_form.html'
    success_url = reverse_lazy('mailing:mailing_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MailingUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing/mailing_form.html'
    success_url = reverse_lazy('mailing:mailing_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class MailingDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Mailing
    template_name = 'mailing/mailing_confirm_delete.html'
    success_url = reverse_lazy('mailing:mailing_list')


# --- Запуск рассылки по требованию (только владелец) ---
@login_required
def run_mailing_view(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    if mailing.owner != request.user:
        messages.error(request, 'Запускать рассылку может только её владелец.')
        return redirect('mailing:mailing_list')

    if request.method == 'POST':
        is_ok, info_message = send_mailing(mailing)
        if is_ok:
            messages.success(request, info_message)
        else:
            messages.error(request, info_message)
    return redirect('mailing:mailing_detail', pk=mailing.pk)


# --- Отключение рассылки менеджером ---
@login_required
@permission_required('mailing.can_disable_mailing', raise_exception=True)
def disable_mailing_view(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    if request.method == 'POST':
        mailing.is_active = False
        mailing.update_status()
        messages.warning(request, f'Рассылка #{mailing.pk} отключена менеджером.')
    return redirect('mailing:mailing_detail', pk=mailing.pk)