from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import Service, Promotion, Booking, Payment, Review, Contact

QUAN_NOI_THANH = [
    'Hoàn Kiếm', 'Đống Đa', 'Hai Bà Trưng', 'Ba Đình',
    'Tây Hồ', 'Cầu Giấy', 'Thanh Xuân', 'Hoàng Mai', 'Long Biên',
    'Hà Đông', 'Sơn Tây', 'Đông Anh', 'Gia Lâm', 'Mê Linh',
]


# ─── TRANG CHỦ ────────────────────────────────────────
def trang_chu(request):
    dich_vu    = Service.objects.filter(is_active=True)[:3]
    khuyen_mai = Promotion.objects.filter(is_active=True)[:3]
    danh_gia   = Review.objects.order_by('-created_at')[:5]
    return render(request, 'core/trang_chu.html', {
        'dich_vu': dich_vu,
        'khuyen_mai': khuyen_mai,
        'danh_gia': danh_gia,
    })


# ─── DỊCH VỤ ──────────────────────────────────────────
def dich_vu(request):
    services = Service.objects.filter(is_active=True)
    return render(request, 'core/dich_vu.html', {'services': services})


def chi_tiet_dich_vu(request, service_id):
    service = get_object_or_404(Service, id=service_id, is_active=True)
    return render(request, 'core/chi_tiet_dich_vu.html', {'service': service})


# ─── ĐẶT LỊCH ─────────────────────────────────────────
def dat_lich(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    error   = None

    if request.method == 'POST':
        customer_name  = request.POST.get('customer_name')
        customer_phone = request.POST.get('customer_phone')
        customer_email = request.POST.get('customer_email', '')
        district       = request.POST.get('district')
        booking_date   = request.POST.get('booking_date')
        time_slot      = request.POST.get('time_slot')
        address        = request.POST.get('address')
        note           = request.POST.get('note', '')
        promotion_code = request.POST.get('promotion_code', '').strip()

        # Kiểm tra vùng phục vụ
        if district not in QUAN_NOI_THANH:
            error = 'Khu vực chưa được hỗ trợ. Chúng tôi phục vụ nội thành Hà Nội.'
        else:
            # Kiểm tra overbooking
            so_lich = Booking.objects.filter(
                booking_date=booking_date,
                time_slot=time_slot,
                status__in=['pending', 'confirmed']
            ).count()

            if so_lich >= 3:
                error = 'Khung giờ này đã kín lịch. Vui lòng chọn khung giờ khác.'
            else:
                # Kiểm tra mã khuyến mãi
                promotion = None
                if promotion_code:
                    today = timezone.now().date()
                    try:
                        promotion = Promotion.objects.get(
                            code=promotion_code,
                            is_active=True,
                            start_date__lte=today,
                            end_date__gte=today
                        )
                    except Promotion.DoesNotExist:
                        error = 'Mã khuyến mãi không hợp lệ hoặc đã hết hạn.'

                if not error:
                    booking = Booking.objects.create(
                        customer_name=customer_name,
                        customer_phone=customer_phone,
                        customer_email=customer_email,
                        service=service,
                        address=address,
                        district=district,
                        booking_date=booking_date,
                        time_slot=time_slot,
                        note=note,
                        promotion=promotion,
                        status='pending'
                    )
                    return redirect('thanh_toan', booking_id=booking.id)

    return render(request, 'core/dat_lich.html', {
        'service':   service,
        'quan_list': QUAN_NOI_THANH,
        'error':     error,
    })


# ─── THANH TOÁN ───────────────────────────────────────
def thanh_toan(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    if booking.promotion:
        giam = booking.promotion.discount_percent
        amount = booking.service.price * (1 - giam / 100)
    else:
        amount = booking.service.price

    if request.method == 'POST':
        method = request.POST.get('method')

        Payment.objects.create(
            booking=booking,
            amount=amount,
            method=method,
            status='pending',
        )

        booking.status = 'confirmed'
        booking.save()

        if method == 'cash':
            return redirect(
                'thanh_toan_ok',
                booking_id=booking.id
            )

        return redirect(
            'qr_payment',
            booking_id=booking.id
        )

    return render(request, 'core/thanh_toan.html', {
        'booking': booking,
        'amount': amount,
    })

def qr_payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    payment = get_object_or_404(Payment, booking=booking)

    return render(request, 'core/qr_payment.html', {
        'booking': booking,
        'payment': payment,
    })

def confirm_payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    payment = get_object_or_404(Payment, booking=booking)

    payment.status = 'success'
    payment.save()

    return redirect('thanh_toan_ok', booking_id=booking.id)


def thanh_toan_ok(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    payment = Payment.objects.get(booking=booking)
    return render(request, 'core/thanh_toan_ok.html', {
        'booking': booking,
        'payment': payment,
    })


# ─── TRA CỨU ĐƠN HÀNG ────────────────────────────────
def tra_cuu(request):
    booking = None
    error   = None

    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        ma_don = request.POST.get('ma_don', '').strip()
        try:
            booking = Booking.objects.get(
                id=ma_don,
                customer_phone=phone
            )
        except Booking.DoesNotExist:
            error = 'Không tìm thấy đơn hàng. Vui lòng kiểm tra lại.'

    return render(request, 'core/tra_cuu.html', {
        'booking': booking,
        'error':   error,
    })


# ─── KHUYẾN MÃI ───────────────────────────────────────
def khuyen_mai(request):
    today      = timezone.now().date()
    promotions = Promotion.objects.filter(is_active=True, end_date__gte=today)
    return render(request, 'core/khuyen_mai.html', {'promotions': promotions})


def chi_tiet_khuyen_mai(request, promo_id):
    promo = get_object_or_404(Promotion, id=promo_id, is_active=True)
    return render(request, 'core/chi_tiet_khuyen_mai.html', {'promo': promo})


# ─── LIÊN HỆ ──────────────────────────────────────────
def lien_he(request):
    success = False
    if request.method == 'POST':
        Contact.objects.create(
            name=request.POST.get('name'),
            phone=request.POST.get('phone'),
            email=request.POST.get('email'),
            message=request.POST.get('message'),
        )
        success = True
    return render(request, 'core/lien_he.html', {'success': success})


# ─── ĐÁNH GIÁ ─────────────────────────────────────────
def danh_gia(request):
    error   = None
    success = False

    if request.method == 'POST':
        ma_don = request.POST.get('ma_don', '').strip()
        phone  = request.POST.get('phone', '').strip()
        try:
            booking = Booking.objects.get(id=ma_don, customer_phone=phone)
            # Kiểm tra đã đánh giá chưa
            if hasattr(booking, 'review'):
                error = 'Đơn hàng này đã được đánh giá rồi.'
            else:
                Review.objects.create(
                    booking=booking,
                    reviewer_name=request.POST.get('reviewer_name'),
                    rating=request.POST.get('rating'),
                    comment=request.POST.get('comment', ''),
                )
                success = True
        except Booking.DoesNotExist:
            error = 'Không tìm thấy đơn hàng. Kiểm tra lại mã đơn và số điện thoại.'

    return render(request, 'core/danh_gia.html', {
        'error':   error,
        'success': success,
    })