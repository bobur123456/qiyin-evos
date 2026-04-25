from django.forms import ModelForm, Form, CharField, PasswordInput
from django.contrib.auth.hashers import make_password
# Bu yerda models.py ichidagi klass nomlarini import qilamiz
from .models import Users, Product 

class UserRegisterForm(ModelForm):
    class Meta:
        model = Users
        fields = ['first_name', 'username', 'password']
        
    def clean_password(self):
        password = self.cleaned_data.get('password')
        return make_password(password)
    
class UserLoginForm(Form):
    username = CharField()
    password = CharField(widget=PasswordInput)

# --- YANGI MAHSULOT QO'SHISH FORMASI ---
class MahsulotYaratishForm(ModelForm):
    class Meta:
        # AGAR ERROR CHIQSA: models.py ni tekshiring, 
        # klass nomi 'Product' bo'lsa 'Product' deb qoldiring, 
        # 'Mahsulotlar' bo'lsa 'Mahsulotlar'ga o'zgartiring.
        model = Product 
        
        # Modelingizdagi maydon (field) nomlari bilan bir xil bo'lishi shart
        fields = ['name', 'category', 'price', 'count']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Har bir maydonga "form-control" klassini qo'shish (dizayn uchun)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})