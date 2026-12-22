from django.conf import settings
from django.db import models

# Common timestamps are inherited by all application models.
class BaseModel(models.Model):
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        abstract = True

class Restaurant(BaseModel):
    name = models.CharField('Название', max_length=100)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Ресторан'
        verbose_name_plural = 'Рестораны'

class Table(BaseModel):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, verbose_name='Ресторан')
    number = models.PositiveIntegerField('Номер столика')

    def __str__(self):
        return f'{self.restaurant}: столик №{self.number}'

    class Meta:
        verbose_name = 'Столик'
        verbose_name_plural = 'Столики'
        unique_together = ('restaurant', 'number')

class Booking(BaseModel):
    table = models.ForeignKey(Table, on_delete=models.PROTECT, verbose_name='Столик')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Пользователь')
    date = models.DateField('Дата')
    time = models.TimeField('Время')
    room = models.CharField('Номер комнаты', max_length=20)

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        constraints = [models.UniqueConstraint(fields=['table', 'date', 'time'], name='unique_table_slot')]

    def __str__(self):
        return f'{self.table}, {self.date} {self.time}'
