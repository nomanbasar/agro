from django import forms
from django.contrib.auth.models import User
from .models import Produce, Order
from .models import Message

class RegisterForm(forms.ModelForm):
    role = forms.ChoiceField(choices=[('farmer','Farmer'),('buyer','Buyer')])
    phone = forms.CharField(max_length=15)
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'password']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

class ProduceForm(forms.ModelForm):
    class Meta:
        model = Produce
        fields = ['item', 'qty', 'price']
        widgets = {
            'item': forms.TextInput(attrs={'placeholder': 'e.g. Tomato'}),
            'qty': forms.NumberInput(attrs={'min': 1}),
            'price': forms.NumberInput(attrs={'step': '0.01', 'min': 0})
        }

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['produce', 'qty']
        widgets = {'qty': forms.NumberInput(attrs={'min': 1})}

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['title', 'body']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Message Title'}),
            'body': forms.Textarea(attrs={'placeholder': 'Write your message...', 'rows': 3}),
        }