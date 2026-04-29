from django.shortcuts import render, redirect
from django.views.generic import TemplateView, ListView, DetailView
from .models import Qirikod,Application, Product,Category, ShoppingCart
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import MahsulotYaratishForm 
from django.shortcuts import render, redirect, get_object_or_404  # <--- Mana shu yerga qo'shildi
from django.views.decorators.http import require_POST
from django.db import transaction

from django.contrib import messages
from django.contrib.auth import login, logout
from apps.forms import UserLoginForm, UserRegisterForm
from apps.mixsins import NotLoginRequiredMixin
from .models import Users
from django.views.generic import TemplateView

from django.views import View
from django.utils import timezone

from .models import (
    Users, 
    Qirikod, 
    Application, 
    Product, 
    Category, 
    ShoppingCart, 
    Order, 
    OrderItem, 
    Coupon,
    Mijoz
)

from django.views.generic import TemplateView,CreateView, FormView


class evosView(ListView):
    model = Category
    template_name = "base.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product'] = Product.objects.all()
        context['category'] = Category.objects.all()
        return context
    
    def get_queryset(self):
        
        category = self.request.GET.get('category')
        
        if category:
            
            return Product.objects.filter(category__name=category).first()
        
        return Product.objects.all()
    
class manzilView(TemplateView):
    template_name = "product/manzil.html"
        
    
    
    
class qirikodView(TemplateView):
    template_name = "product/evos.html"
    
    

class MalumotView(ListView):
    model = Qirikod
    template_name = "product/hamkorlar.html"
    context_object_name = "products"
    
    
    

class turarjoyView(TemplateView):    
    template_name = "product/turar_joy.html"
   



def save_application(request):
    if request.method == 'POST':
        person_type = request.POST.get('person_type')
        full_name = request.POST.get('full_name')
        inn = request.POST.get('inn')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        area = request.POST.get('area')
        files = request.FILES.get('files') # Rasm yoki fayl

        # Bazaga saqlash
        Application.objects.create(
            person_type=person_type,
            full_name=full_name,
            inn=inn,
            email=email,
            phone=phone,
            area=area,
            file=files
        )
        return render(request, 'success.html') 
    
    return render(request, 'evos_form.html')

class ProductDetailView(DetailView):
    model = Product
    template_name = 'product/product_detail.html'
    context_object_name = 'product'
    slug_field = "slug"
    




class savatView(TemplateView):
    template_name = 'product/savat.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Savatdagi mahsulotlar (Sessiyadan olish o'rniga hozircha bazadan test uchun)
        products = Product.objects.filter(is_active=True)[:2] 
        
        cart_items = []
        total_price = 0
        
        for prod in products:
            quantity = 1 
            
            # Agar modelingizda sale (chegirma) bo'lsa, narxni hisoblaymiz
            current_price = prod.price
            if prod.sale > 0:
                current_price = prod.price * (100 - prod.sale) / 100
                
            item_total = current_price * quantity
            total_price += item_total
            
            cart_items.append({
                'product': prod,
                'quantity': quantity,
                'subtotal': int(item_total)  # HTMLdagi subtotal bilan mos kelishi uchun
            })
            
        context['cart_items'] = cart_items
        context['total_price'] = int(total_price)
        return context





@login_required(login_url='login')
def add_to_cart(request):
    
    if request.method == "POST":
        data = request.POST
        product_id = data.get('product')
        user_id = request.user.id
        new_cart = ShoppingCart.objects.create(
            product_id=product_id,
            user_id=user_id
        )
        new_cart.save()
        
        return redirect('shopping_cart')


@login_required(login_url='login')
def remove_to_cart(request, pk):
    product_id = pk
    user_id = request.user.id
    db_card = ShoppingCart.objects.filter(id=product_id, user_id=user_id)
    if db_card.exists():
        db_card.delete()
        return redirect('shopping_cart')
    return redirect('shopping_cart')




class UserRegisterView(NotLoginRequiredMixin, CreateView):
    model = Users
    form_class = UserRegisterForm
    template_name = 'auth/register.html'
    success_url = '/'



class UserLoginView(NotLoginRequiredMixin, FormView):
    form_class = UserLoginForm
    template_name = 'auth/login.html'
    success_url = '/'






 

class chekautView(LoginRequiredMixin, View):
    template_name = 'product/chekaut.html'

    def get(self, request):
        cart = request.session.get('cart', {})
        total_price = 0
        items_list = []

        for product_id, item_data in cart.items():
            try:
                product = Product.objects.get(id=product_id)
                quantity = int(item_data.get('quantity', 1))
                
                current_price = product.price
                if product.sale and product.sale > 0:
                    current_price = product.price * (1 - product.sale / 100)
                
                total_item_price = current_price * quantity
                total_price += total_item_price
                
                items_list.append({
                    'product': product, 
                    'quantity': quantity, 
                    'item_total': total_item_price
                })
            except Product.DoesNotExist:
                continue

        context = {
            'items': items_list,
            'jami_narx': int(total_price),
        }
        return render(request, self.template_name, context)

    @transaction.atomic
    def post(self, request):
        address = request.POST.get('address')
        phone = request.POST.get('phone')
        payment_method = request.POST.get('payment_method')
        cart = request.session.get('cart', {})

        if not cart:
            return redirect('order')

        # 1. Order yaratish
        order = Order.objects.create(
            user=request.user,
            address=address,
            phone=phone,
            payment_method=payment_method,
            is_status='pending'
        )

        # 2. OrderItem ga ko'chirish
        for product_id, item_data in cart.items():
            try:
                product = Product.objects.get(id=product_id)
                quantity = int(item_data.get('quantity', 1))
                
                price = product.price
                if product.sale and product.sale > 0:    
                    price = product.price * (1 - product.sale / 100)
                
                OrderItem.objects.create(
                    order=order,
                    product_name=product.name, 
                    price=price,
                    quantity=quantity
                )
            except Product.DoesNotExist:
                continue

        # 3. Savatni tozalash
        request.session['cart'] = {}
        request.session.modified = True 
        
        return redirect('order') # 'order' nomli url borligiga ishonch hosil qiling
        
class kartaView(TemplateView):
    template_name = 'product/carta.html'



class yangilikView(TemplateView):
    template_name = 'bizhaqimizda/yangiliklar.html'


class kontaklarView(TemplateView):
    template_name = 'bizhaqimizda/kontaklar.html'


class filyalView(TemplateView):
    template_name = 'bizhaqimizda/filyalar.html'




class vacaView(TemplateView):
    template_name = 'bizhaqimizda/vacancy.html'


class arizaView(TemplateView):
    template_name = 'bizhaqimizda/ariz_topshirish.html'




class tableView(TemplateView):
    template_name = 'bizhaqimizda/table.html'



class akvagrimView(TemplateView):
    template_name = 'kids/akvagrim.html'



class uyingohView(TemplateView):
    template_name = 'kids/maydoncha.html'



class sovgaView(TemplateView):
    template_name = 'kids/bayram.html'


class ShoppingCartList(LoginRequiredMixin, TemplateView):
    template_name = 'product/shopping-cart.html'
    login_url = 'login'

    def post(self, request, *args, **kwargs):
        """Promokodni qabul qilish qismi"""
        promo_code = request.POST.get('promo_code')
        if promo_code:
            try:
                # Kodni bazadan tekshirish
                coupon = Coupon.objects.get(code__iexact=promo_code, active=True)
                
                # Vaqtini va limitini tekshirish
                if coupon.valid_to >= timezone.now() and coupon.used_count < coupon.usage_limit:
                    request.session['discount_percent'] = coupon.discount_percent
                    messages.success(request, f"{coupon.discount_percent}% chegirma qo'llanildi!")
                else:
                    messages.error(request, "Bu promokod muddati tugagan.")
                    request.session['discount_percent'] = 0
            except Coupon.DoesNotExist:
                messages.error(request, "Bunday promokod mavjud emas.")
                request.session['discount_percent'] = 0
        
        return redirect('shopping_cart')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Savatchadagi mahsulotlar
        cart_items = ShoppingCart.objects.filter(user=user)
        
        # Jami narxni hisoblash
        total_price = sum(item.product.price for item in cart_items)
        
        # Sessiyadan chegirma foizini olish
        discount_percent = self.request.session.get('discount_percent', 0)
        
        # Chegirma miqdori va yakuniy narx
        discount_amount = (total_price * discount_percent) / 100
        final_price = total_price - discount_amount

        context['cart_items'] = cart_items
        context['total_price'] = total_price
        context['final_price'] = final_price
        context['discount_percent'] = discount_percent
        return context



class orderView (ListView):
    model = Product
    template_name = 'order/operator.html'  # O'zingizning manzilingizni qo'ying
    context_object_name = 'items'  # Template ichida {% for item in items %} ishlatish uchun
    
    def get_queryset(self):
        # Bazadan hamma narsani bir vaqtda va tartiblangan holda olamiz
        return Product.objects.select_related('category').all().order_by('-id')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        all_items = self.get_queryset()
        
        # 1. Jami mahsulotlar soni
        context['total_count'] = all_items.count()
        
        # 2. Omborda tugaganlari (count = 0)
        context['out_of_stock'] = all_items.filter(count=0).count()
        
        # 3. Faol (sotuvda) mahsulotlar soni
        context['active_count'] = all_items.filter(is_active=True).count()
        
        # 4. Jami mahsulotlarning umumiy qiymati (Narxi * Soni)
        # Buni Python orqali hisoblaymiz:
        total_value = sum(item.price * item.count for item in all_items)
        context['total_inventory_value'] = total_value
        
        return context



# Umumiy Dashboard (Function-based)
@login_required
def dashboard_view(request):
    # Foydalanuvchi turiga qarab filtrlash
    user_type = getattr(request.user, 'user_type', 'customer')
    
    if user_type in ['admin', 'operator']:
        orders = Order.objects.all().order_by('-created_at')
    else:
        # Mijoz faqat o'zinikini ko'radi
        orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    # Statistika (Optimallashtirilgan variant)
    total_orders = orders.count()
    new_orders = orders.filter(is_status='pending').count()
    total_revenue = sum(order.total_order_price for order in orders)

    context = {
        'order_list': orders,
        'total_count': total_orders,
        'new_count': new_orders,
        'total_revenue': total_revenue,
    }
    
    return render(request, 'order/dashboard.html', context)

class order_detailView(DetailView):
    model = Order
    template_name = 'order/order_detail.html' # O'zingizning shabloningiz nomi
    context_object_name = 'order'



# class orderView(TemplateView):
#     template_name = 'order/order.html'



class dashboardView(TemplateView):
    template_name = 'order/dashboard.html'



class MijozView(ListView):
    model = Mijoz
    template_name = 'order/mijoz.html'
    context_object_name = 'Mijoz' 


class MahsulotlarView(ListView): # Birinchi harfni katta qiling (yaxshi praktika)
    model = Product
    template_name = 'order/mahsulotlar.html'
    context_object_name = 'products'
@require_POST
def mahsulot_ochirish(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    return redirect('mahsulotlar_url') 


class sozlamalarView(TemplateView):
    template_name = 'order/sozlamalar.html'





class yangilikView(TemplateView):
    template_name = 'order/yangi_mahsulot.html'



def mahsulot_tahrirlash(request, pk):
    # Bazadan tahrirlanadigan mahsulotni topamiz
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == "POST":
        # Formadan kelgan ma'lumotlarni modelga yuklaymiz
        product.name = request.POST.get('nomi')
        product.price = request.POST.get('narxi')
        # Agar modelingizda boshqa maydonlar bo'lsa, ularni ham qo'shing
        # Masalan: product.category_id = request.POST.get('kategoriya')
        
        product.save() # O'zgarishlarni saqlash
        messages.success(request, "Mahsulot muvaffaqiyatli yangilandi! ✅")
        return redirect('mahsulotlar_url') # Mahsulotlar ro'yxatiga qaytish

    return render(request, 'order/yangi_mahsulot.html', {'product': product, 'is_edit': True})

@require_POST
def mahsulot_count_yangilash(request, pk, action):
    product = get_object_or_404(Product, pk=pk)
    if action == 'plus':
        product.count += 1
    elif action == 'minus' and product.count > 0:
        product.count -= 1
    product.save()
    return redirect(request.META.get('HTTP_REFERER', 'mahsulotlar'))