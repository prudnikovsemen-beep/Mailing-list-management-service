# mailing/services.py
"""Создаем файл. Вынесем логику ручной отправки в отдельный файл mailing/services.py,
чтобы её можно было вызывать и по кнопке на сайте, и из консольной команды (management command)."""

from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail
from django.utils import timezone
from .models import Mailing, MailingAttempt, Client


def send_mailing(mailing):
    mailing.update_status()

    if not mailing.is_active:
        return False, 'Рассылка отключена менеджером и не может быть запущена.'

    now = timezone.now()
    if not (mailing.start_time <= now <= mailing.end_time):
        return False, 'Невозможно запустить рассылку: текущее время вне диапазона отправки.'

    recipients = mailing.recipients.all()
    if not recipients.exists():
        return False, 'В рассылке не выбрано ни одного получателя.'

    success_count = 0
    error_count = 0
    attempts = []

    for recipient in recipients:
        try:
            send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient.email],
                fail_silently=False,
            )
            attempts.append(
                MailingAttempt(
                    mailing=mailing,
                    status=MailingAttempt.STATUS_SUCCESS,
                    server_response=f'Письмо успешно отправлено на {recipient.email}',
                )
            )
            success_count += 1
        except Exception as e:
            attempts.append(
                MailingAttempt(
                    mailing=mailing,
                    status=MailingAttempt.STATUS_FAILED,
                    server_response=str(e),
                )
            )
            error_count += 1

    if attempts:
        MailingAttempt.objects.bulk_create(attempts)

    return True, f'Рассылка выполнена. Успешно: {success_count}, с ошибкой: {error_count}.'


def get_home_statistics():
    """Возвращает статистику для главной страницы с кешированием в Redis."""
    cache_key = 'home_statistics'
    stats = cache.get(cache_key)

    if stats is None:
        now = timezone.now()
        all_mailings = Mailing.objects.all()
        for mailing in all_mailings:
            mailing.update_status()

        stats = {
            'total_mailings': all_mailings.count(),
            'active_mailings': Mailing.objects.filter(
                start_time__lte=now,
                end_time__gte=now,
                status=Mailing.STATUS_STARTED,
                is_active=True,
            ).count(),
            'unique_clients': Client.objects.count(),
        }
        cache.set(cache_key, stats, 60)

    return stats
