from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from core.models import Booking, Payment, Service, Contact, Review
from django.utils import timezone


def admin_login(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user and user.is_staff:
            login(request, user)
            return redirect('dashboard')
        else:
            error = 'Sai tài khoản hoặc mật khẩu'
    return render(request, 'account/login.html', {'error': error})


def admin_logout(request):
    logout(request)
    return redirect('admin_login')


@login_required
def dashboard(request):
    today = timezone.now().date()
    stats = {
        'tong_booking':    Booking.objects.count(),
        'cho_xac_nhan':    Booking.objects.filter(status='pending').count(),
        'hom_nay':         Booking.objects.filter(booking_date=today).count(),
        'tong_doanh_thu':  sum(
            p.amount for p in Payment.objects.filter(status='success')
        ),
        'lien_he_chua_doc': Contact.objects.filter(is_read=False).count(),
    }
    booking_moi = Booking.objects.order_by('-created_at')[:10]
    return render(request, 'account/dashboard.html', {
        'stats': stats,
        'booking_moi': booking_moi,
    })
