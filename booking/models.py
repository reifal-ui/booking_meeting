from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.exceptions import ValidationError

# Create your models here.

class Room(models.Model):
    name = models.CharField(max_length=100)
    capacity = models.IntegerField()
    location = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
    
    class Meta:
        db_table = 'rooms'

class Booking(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Dikonfirmasi'),
        ('cancelled', 'Dibatalkan'),
    ]

    # untuk Relasi ke tabel lain
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    agenda = models.CharField(max_length=200)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.agenda} - {self.room.name}"
    
    '''
    Ini adalah methode validasi untuk booking.
    Kenapa pakai clean() dan bukan metode validasi bawaan Django?
    Karena kita ingin melakukan validasi yang lebih kompleks
    seperti memeriksa bentrok dengan booking lain.
    '''
    def clean(self):

        # Validasi untuk memastikan waktu mulai dan selesai
        if self.start_time >= self.end_time:
            raise ValidationError("Waktu mulai harus lebih awal dari waktu selesai.")
        
        # Validasi untuk memastikan waktu mulai tidak di masa lalu
        if self.start_time < timezone.now():
            raise ValidationError("Tidak bisa booking untuk waktu yang sudah lewat.")
        
        other_bookings = Booking.objects.filter(
            room = self.room,
            status = 'confirmed',
        )
        # Jika booking ini sudah ada (update), kita harus mengecualikan dirinya sendiri
        # dari pengecekan bentrok
        # untuk menghindari bentrok dengan booking yang sama.
        # Misalnya, jika kita mengupdate booking yang sama,
        # kita tidak ingin memicu validasi bentrok dengan booking itu sendiri.
        if self.pk:
            other_bookings = other_bookings.exclude(pk=self.pk)

            for booking in other_bookings:
                if (self.start_time < booking.end_time and
                    self.end_time > booking.start_time):
                    raise ValidationError(
                        f"Bentrok dengan Booking: {booking.agenda} "
                        f"pada {booking.start_time.strftime('%Y-%m-%d %H:%M')}"
                    )
                
    '''
    menambahkan metode save untuk memastikan validasi dijalankan
    sebelum menyimpan booking.
    Ini akan memastikan bahwa setiap kali kita menyimpan booking,
    validasi yang telah kita buat di metode clean() akan dijalankan.
    '''
    def save(self, *args, **kwargs): #Supaya kalau save() dipanggil dengan berbagai macam argumen (misalnya update_fields, force_insert, force_update), method override ini tetap bisa menerima dan meneruskannya ke method save() asli via super().save(*args, **kwargs).
        self.clean()
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'bookings'
        ordering = ['-start_time']