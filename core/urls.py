from django.urls import path
from . import views

urlpatterns = [
    path('', views.trang_chu, name='trang_chu'),

    path('dich-vu/', views.dich_vu, name='dich_vu'),
    path('dich-vu/<int:service_id>/', views.chi_tiet_dich_vu, name='chi_tiet_dich_vu'),

    path('dat-lich/<int:service_id>/', views.dat_lich, name='dat_lich'),

    path('thanh-toan/<int:booking_id>/', views.thanh_toan, name='thanh_toan'),
    path('thanh-toan-ok/<int:booking_id>/', views.thanh_toan_ok, name='thanh_toan_ok'),

    path('qr-payment/<int:booking_id>/', views.qr_payment, name='qr_payment'),
    path('confirm-payment/<int:booking_id>/', views.confirm_payment, name='confirm_payment'),

    path('tra-cuu/', views.tra_cuu, name='tra_cuu'),

    path('khuyen-mai/', views.khuyen_mai, name='khuyen_mai'),
    path('khuyen-mai/<int:promo_id>/', views.chi_tiet_khuyen_mai, name='chi_tiet_khuyen_mai'),

    path('lien-he/', views.lien_he, name='lien_he'),

    path('danh-gia/', views.danh_gia, name='danh_gia'),
]
