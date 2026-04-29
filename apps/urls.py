from django.urls import path
from django.db import transaction  # <--- Bu transaction.atomic uchun shart!
from django.shortcuts import render, redirect # <--- redirect ishlashi uchun
from . import views

urlpatterns = [
    # Asosiy sahifalar
    path('', views.evosView.as_view(), name='aa'),
    path('qirikod/', views.qirikodView.as_view(), name='qirikod'),
    path('malumot/', views.MalumotView.as_view(), name='malumot'),
    path('turarjoy/', views.turarjoyView.as_view(), name='turarjoy'),
    path('manzil/', views.manzilView.as_view(), name='manzil'),
    
    # Avtorizatsiya
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('register/', views.UserRegisterView.as_view(), name='register'),
    
    # Savatcha va Buyurtma
    path('shopping-cart/', views.ShoppingCartList.as_view(), name='shopping_cart'),
    path('savat/', views.savatView.as_view(), name='savat'),
    # 'chekaut/' ni 'checkout/' ga almashtiring
    path('checkout/', views.chekautView.as_view(), name='checkout'),
    path('add-to-cart/', views.add_to_cart, name='add_cart'),
    path('remove-to-cart/<int:pk>/', views.remove_to_cart, name='remove-cart'),
    path('carta/', views.kartaView.as_view(), name='carta'),
    
    # Admin / Operator qismi
    path('mijoz/', views.MijozView.as_view(), name='mijoz'),
    path('sozlamalar/', views.sozlamalarView.as_view(), name='sozlamalar'),
    # BU YERDA views. qo'shildi:
    path('order/', views.orderView.as_view(), name='order'),
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Mahsulotlar
    path('mahsulotlar/', views.MahsulotlarView.as_view(), name='mahsulotlar_url'),
    path('mahsulot-ochirish/<int:pk>/', views.mahsulot_ochirish, name='mahsulot_ochirish'),
    path('product/<slug:slug>/', views.ProductDetailView.as_view(), name='product'),
    path('mahsulot/count/<int:pk>/<str:action>/', views.mahsulot_count_yangilash, name='update_count'),
    
    # Yangiliklar va Yangi mahsulot
    path('yangilik/', views.yangilikView.as_view(), name='yangilik'),
    path('makk/', views.yangilikView.as_view(), name='makk'),   
    path('mahsulot/tahrirlash/<int:pk>/', views.mahsulot_tahrirlash, name='edit_mahsulot'),      

    # Biz haqimizda va boshqalar
    path('kontaklar/', views.kontaklarView.as_view(), name='kontaklar'),
    path('felyal/', views.filyalView.as_view(), name='felyal'),
    path('vaca/', views.vacaView.as_view(), name='vaca'),
    path('ariza/', views.arizaView.as_view(), name='ariza'),
    path('table/', views.tableView.as_view(), name='table'),

    # Bolalar uchun (Kids)
    path('akvagrim/', views.akvagrimView.as_view(), name='akvagrim'),
    path('uyingoh/', views.uyingohView.as_view(), name='uyingoh'),
    path('sovga/', views.sovgaView.as_view(), name='sovga'),

    # Arizalar yuborish
    path('turarjoy/ariza/', views.save_application, name='evos_form'),
    path('turarjoy/save/', views.save_application, name='save_application'),

]