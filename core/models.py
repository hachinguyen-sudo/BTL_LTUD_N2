from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Service(models.Model):
    name           = models.CharField(max_length=100, verbose_name="Tên dịch vụ")
    description    = models.TextField(verbose_name="Mô tả")
    price          = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Giá (VNĐ)")
    duration_hours = models.IntegerField(verbose_name="Thời gian (giờ)")
    image          = models.ImageField(upload_to='services/', blank=True, verbose_name="Hình ảnh")
    is_active      = models.BooleanField(default=True, verbose_name="Đang hoạt động")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Dịch vụ"


class Promotion(models.Model):
    code             = models.CharField(max_length=20, unique=True, verbose_name="Mã code")
    description      = models.TextField(verbose_name="Mô tả")
    discount_percent = models.IntegerField(
                           validators=[MinValueValidator(1), MaxValueValidator(100)],
                           verbose_name="Giảm giá (%)")
    start_date       = models.DateField(verbose_name="Ngày bắt đầu")
    end_date         = models.DateField(verbose_name="Ngày kết thúc")
    is_active        = models.BooleanField(default=True, verbose_name="Còn hiệu lực")

    def __str__(self):
        return f"{self.code} – {self.discount_percent}%"

    class Meta:
        verbose_name = "Khuyến mãi"


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending',   'Chờ xác nhận'),
        ('confirmed', 'Đã xác nhận'),
        ('cancelled', 'Đã huỷ'),
        ('done',      'Hoàn thành'),
    ]
    TIME_SLOTS = [
        ('07:00-09:00', '07:00 – 09:00'),
        ('09:00-11:00', '09:00 – 11:00'),
        ('13:00-15:00', '13:00 – 15:00'),
        ('15:00-17:00', '15:00 – 17:00'),
    ]

    # Thông tin khách — tự điền, không cần đăng nhập
    customer_name  = models.CharField(max_length=100, verbose_name="Tên khách hàng")
    customer_phone = models.CharField(max_length=15,  verbose_name="Số điện thoại")
    customer_email = models.EmailField(blank=True,    verbose_name="Email")

    # Thông tin lịch hẹn
    service      = models.ForeignKey(Service, on_delete=models.CASCADE, verbose_name="Dịch vụ")
    address      = models.TextField(verbose_name="Địa chỉ")
    district     = models.CharField(max_length=50, verbose_name="Quận/Huyện")
    booking_date = models.DateField(verbose_name="Ngày thực hiện")
    time_slot    = models.CharField(max_length=20, choices=TIME_SLOTS, verbose_name="Khung giờ")
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES,
                                    default='pending', verbose_name="Trạng thái")
    note         = models.TextField(blank=True, verbose_name="Ghi chú")
    promotion    = models.ForeignKey(Promotion, on_delete=models.SET_NULL,
                                     null=True, blank=True, verbose_name="Khuyến mãi")
    created_at   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"#{self.id} – {self.customer_name} – {self.booking_date}"

    class Meta:
        verbose_name = "Đặt lịch"


class Payment(models.Model):
    METHOD_CHOICES = [
        ('cash', 'Tiền mặt'),
        ('bank_transfer', 'Chuyển khoản'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Chờ thanh toán'),
        ('success', 'Đã thanh toán'),
    ]

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        verbose_name="Lịch đặt"
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Số tiền"
    )

    method = models.CharField(
        max_length=20,
        choices=METHOD_CHOICES,
        verbose_name="Hình thức thanh toán"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Trạng thái thanh toán"
    )

    paid_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"Thanh toán #{self.id}"

    class Meta:
        verbose_name = "Thanh toán"


class Review(models.Model):
    booking       = models.OneToOneField(Booking, on_delete=models.CASCADE, verbose_name="Lịch đặt")
    reviewer_name = models.CharField(max_length=100, verbose_name="Tên người đánh giá")
    rating        = models.IntegerField(
                        validators=[MinValueValidator(1), MaxValueValidator(5)],
                        verbose_name="Điểm (1–5)")
    comment       = models.TextField(blank=True, verbose_name="Nội dung")
    created_at    = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Đánh giá #{self.id} – {self.reviewer_name}"

    class Meta:
        verbose_name = "Đánh giá"


class Contact(models.Model):
    name       = models.CharField(max_length=100, verbose_name="Họ tên")
    phone      = models.CharField(max_length=15,  verbose_name="Số điện thoại")
    email      = models.EmailField(verbose_name="Email")
    message    = models.TextField(verbose_name="Nội dung")
    created_at = models.DateTimeField(auto_now_add=True)
    is_read    = models.BooleanField(default=False, verbose_name="Đã đọc")

    def __str__(self):
        return f"Liên hệ từ {self.name}"

    class Meta:
        verbose_name = "Liên hệ"