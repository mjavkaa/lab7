from django import forms
from django.contrib import admin
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import path
from django.utils import timezone
from openpyxl import Workbook
from .models import Restaurant, Table, Booking

MODELS = {'restaurants': Restaurant, 'tables': Table, 'bookings': Booking}

class ReportForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for key, model in MODELS.items():
            self.fields[key] = forms.MultipleChoiceField(label=model._meta.verbose_name_plural, required=False, widget=forms.CheckboxSelectMultiple, choices=[(field.name, field.verbose_name) for field in model._meta.fields])

    def clean(self):
        data = super().clean()
        if not any(data.values()):
            raise forms.ValidationError('Выберите хотя бы одно поле.')
        return data

class HotelAdmin(admin.AdminSite):
    site_header = 'Управление Amanpulo'
    site_title = 'Amanpulo'

    def get_urls(self):
        return [path('report/', self.admin_view(self.report), name='report')] + super().get_urls()

    def report(self, request):
        from django.core.exceptions import PermissionDenied
        if not request.user.is_superuser:
            raise PermissionDenied
        form = ReportForm(request.POST or None)
        if request.method == 'POST' and form.is_valid():
            workbook = Workbook()
            workbook.remove(workbook.active)
            # Each selected table becomes a separate worksheet.
            for key, model in MODELS.items():
                fields = form.cleaned_data[key]
                if not fields:
                    continue
                sheet = workbook.create_sheet(str(model._meta.verbose_name_plural))
                sheet.append([str(model._meta.get_field(name).verbose_name) for name in fields])
                for obj in model.objects.all():
                    values = []
                    for name in fields:
                        value = getattr(obj, name)
                        if timezone.is_aware(value) if hasattr(value, 'tzinfo') else False:
                            value = timezone.localtime(value).replace(tzinfo=None)
                        if isinstance(value, str) or hasattr(value, '_meta'):
                            value = str(value)
                            if value.startswith(('=', '+', '-', '@')):
                                value = "'" + value
                        values.append(value)
                    sheet.append(values)
            response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = 'attachment; filename="amanpulo.xlsx"'
            workbook.save(response)
            return response
        return render(request, 'admin/report.html', {**self.each_context(request), 'form': form, 'title': 'Выгрузка отчёта XLSX'})

hotel_admin = HotelAdmin()
from django.contrib.auth.models import User, Group
from django.contrib.auth.admin import UserAdmin, GroupAdmin
hotel_admin.register(User, UserAdmin)
hotel_admin.register(Group, GroupAdmin)
hotel_admin.register(Restaurant)
hotel_admin.register(Table)
hotel_admin.register(Booking)
