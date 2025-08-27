from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Room, Booking
from .forms import LoginForm, BookingForm

# Create your views here.

def dashboard(request):
    rooms = Room.objects.filter(is_active=True)

    selected_room_id = request.GET.get('room')
    # menentukan selected room
    if selected_room_id:
        try:
            selected_room = rooms.get(id=selected_room_id)
        except Room.DoesNotExist:
            selected_room = rooms.first()
    else:
        selected_room = rooms.first()

    bookings = []
    if selected_room:
        today = timezone.now().date()

        monday = today - timedelta(days=today.weekday())
        sunday = monday + timedelta(days=6)

        weekly_bookings = Booking.objects.filter(
            room=selected_room,
            start_time__date__gte=monday,
            start_time__date__lte=sunday,
            status='confirmed'
        ).order_by('start_time')

        for booking in weekly_bookings:
            bookings.append({
                'id': booking.id,
                'agenda': booking.agenda,
                'start_time': booking.start_time,
                'end_time': booking.end_time,
                'user_name': booking.user.get_full_name() or booking.user.username,
                'day': booking.start_time.strftime('%A'),
                'date': booking.start_time.date(),
                'start_hour': booking.start_time.strftime('%H:%M'),
                'end_hour': booking.end_time.strftime('%H:%M')
            })
    
    today = timezone.now().date()
    monday = today - timedelta(days=today.weekday())
    week_days = []

    for i in range(7):
        day = monday + timedelta(days=i)
        week_days.append({
            'date': day,
            'name': day.strftime('%A'),
            'short': day.strftime('%a'),
            'day_num': day.day,
            'is_today': day == today
        })
    
    context = {
        'rooms': rooms,
        'selected_room': selected_room,
        'bookings': bookings,
        'week_days': week_days,
        'today': today
    }

    return render(request, 'booking/dashboard.html', context)

def user_login(request):

    if request.user.is_authenticated:
        return redirect('/')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Selamat datang, {user.username}!')

            next_url = request.GET.get('next', '/')
            return redirect(next_url)
        else:
            messages.error(request, 'Username atau passweord salah.')
    else:
        form = LoginForm()

    return render(request, 'booking/login.html', {'form': form})

@login_required
def create_booking(request, room_id):
    room = get_object_or_404(Room, id=room_id, is_active=True)

    if request.method == 'POST':
        form = BookingForm(request.POST)
        form.instance.room = room   # <-- tambahkan ini
        form.instance.user = request.user

        if form.is_valid():
            booking = form.save()
            messages.success(request, 'Booking berhasil dibuat!')
            return redirect('/?room=' + str(room.id))
        else:
            messages.error(request, 'Form tidak valid.')
    else:
        form = BookingForm()

    return render(request, 'booking/create_booking.html', {
        'form': form,
        'room': room
    })



@login_required
def my_bookings(request):
    """
    Jadwal saya - lihat booking yang udah dibuat
    
    Requirement: "halaman di mana pengguna dapat melihat daftar 
    semua jadwal yang telah mereka buat"
    """

    my_bookings = Booking.objects.filter(
        user= request.user
    ).select_related('room').order_by('-start_time')

    now = timezone.now()
    upcoming = my_bookings.filter(start_time__gte=now, status='confirmed')
    past = my_bookings.filter(start_time__lt=now)

    return render(request, 'booking/my_bookings.html', {
        'upcoming_bookings': upcoming,
        'past_bookings': past
    })

@login_required
def cancel_booking(request, booking_id):
    """
    Batalkan booking
    
    Requirement: "tombol untuk membatalkan booking mereka sendiri"
    
    Alur:
    1. Cek booking ada
    2. Cek permission (yang buat atau admin)  
    3. Update status jadi cancelled
    4. Redirect balik
    """

    booking = get_object_or_404(Booking, id=booking_id)

    if booking.user != request.user and not request.user.is_staff:
        messages.error(request, 'Anda tidak bisa membatalkan booking orang lain.')
        return redirect('my_bookings')
    
    if booking.start_time < timezone.now():
        messages.error(request, 'Bookinh yang sudah dimulai tidak bisa di batalkan.')
        return redirect('my_bookings')
    
    booking.status = 'cancelled'
    booking.save()

    messages.success(request, f'Booking "{booking.agenda}" berhasil dibatalkan.')
    return redirect('my_bookings')