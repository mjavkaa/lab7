from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import IntegrityError, transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .models import Table, Booking
from .forms import BookingForm

def home(request):
    query = request.GET.get('q', '').strip()
    tables = Table.objects.select_related('restaurant').order_by('number')
    if query:
        tables = tables.filter(number=int(query)) if query.isdecimal() and len(query) < 9 else tables.filter(restaurant__name__icontains=query)
    return render(request, 'home.html', {'tables': tables, 'query': query})

def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect('home')
    return render(request, 'form.html', {'form': form, 'title': 'Регистрация'})

@login_required
def book(request, pk):
    table = get_object_or_404(Table, pk=pk)
    form = BookingForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        booking = form.save(commit=False)
        booking.table = table
        booking.user = request.user
        # The database constraint also prevents concurrent duplicate bookings.
        try:
            with transaction.atomic():
                booking.save()
            return redirect('my_bookings')
        except IntegrityError:
            form.add_error(None, 'Этот столик уже занят на выбранное время.')
    return render(request, 'form.html', {'form': form, 'title': f'Бронирование столика №{table.number}'})

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related('table__restaurant').order_by('date', 'time')
    return render(request, 'my.html', {'bookings': bookings})

@login_required
@require_POST
def cancel(request, pk):
    get_object_or_404(Booking, pk=pk, user=request.user).delete()
    return redirect('my_bookings')
