from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Користувач")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="Аватар")
    bio = models.TextField(max_length=500, blank=True, verbose_name="Про себе")
    quiz_answers = models.JSONField(default=dict, blank=True, verbose_name="Відповіді на тест сумісності")

    def __str__(self):
        return f"Профіль {self.user.username}"


class Trip(models.Model):
    title = models.CharField(max_length=200, verbose_name="Назва поїздки")
    description = models.TextField(verbose_name="Деталі та вимоги до попутників")
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hosted_trips', verbose_name="Організатор")
    start_date = models.DateField(verbose_name="Дата початку")
    end_date = models.DateField(verbose_name="Дата закінчення")
    max_slots = models.PositiveIntegerField(verbose_name="Максимум попутників")
    is_active = models.BooleanField(default=True, verbose_name="Актуально")

    def __str__(self):
        return self.title


class JoinRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Очікує рішення'),
        ('approved', 'Схвалено'),
        ('rejected', 'Відхилено'),
    ]
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='requests', verbose_name="Поїздка")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trip_requests', verbose_name="Кандидат")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending', verbose_name="Статус")
    compatibility_rate = models.PositiveIntegerField(default=0, verbose_name="Відсоток сумісності")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Заявка від {self.user.username} (Сумісність: {self.compatibility_rate}%)"


class Message(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='messages', verbose_name="Чат поїздки")
    sender = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Відправник")
    text = models.TextField(verbose_name="Текст повідомлення")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Надіслано")

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender.username}: {self.text[:30]}[...]"
