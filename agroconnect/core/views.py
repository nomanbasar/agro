from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Profile, Produce, Order, Message
from .forms import RegisterForm, ProduceForm, OrderForm, MessageForm
from django.shortcuts import get_object_or_404

# === Registration ===
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(
                user=user,
                role=form.cleaned_data['role'],
                phone=form.cleaned_data['phone']
            )
            messages.success(request, "Registered! Wait for admin approval.")
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})

# # === Login / Logout ===
# def user_login(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         password = request.POST['password']
#         user = authenticate(request, username=username, password=password)
#         if user:
#             profile = Profile.objects.get(user=user)
#             if profile.approved:
#                 login(request, user)
#                 return redirect('dashboard')
#             else:
#                 messages.error(request, "Account not approved yet.")
#         else:
#             messages.error(request, "Invalid credentials.")
#     return render(request, 'login.html')

def user_logout(request):
    logout(request)
    return redirect('login')

# === Login / Logout ===
def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            if user.is_superuser:
                login(request, user)
                return redirect('dashboard')
            else:
                try:
                    profile = Profile.objects.get(user=user)
                    if profile.approved:
                        login(request, user)
                        return redirect('dashboard')
                    else:
                        messages.error(request, "Your account is pending approval.")
                except Profile.DoesNotExist:
                    messages.error(request, "Profile not found. Contact administrator.")
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, 'login.html')

# # === Dashboard ===
# @login_required
# def dashboard(request):
#     profile = Profile.objects.get(user=request.user)
#     return render(request, 'dashboard.html', {'profile': profile})

@login_required
def dashboard(request):
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        if request.user.is_superuser:
            return render(request, 'dashboard.html', {'profile': None})
        else:
            messages.error(request, "Your profile is missing. Contact admin.")
            return redirect('login')

    return render(request, 'dashboard.html', {'profile': profile})

# === Farmer Panel ===
@login_required
def farmer_panel(request):
    if Profile.objects.get(user=request.user).role != 'farmer':
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ProduceForm(request.POST)
        if form.is_valid():
            produce = form.save(commit=False)
            produce.farmer = request.user
            produce.save()
            messages.success(request, "Produce added!")
            return redirect('farmer_panel')
    else:
        form = ProduceForm()

    produce_list = Produce.objects.filter(farmer=request.user).order_by('-added_on')
    orders = Order.objects.filter(produce__farmer=request.user).select_related('buyer', 'produce')
    return render(request, 'farmer.html', {
        'form': form, 'produce_list': produce_list, 'orders': orders
    })

# === Buyer Panel ===
@login_required
def buyer_panel(request):
    if Profile.objects.get(user=request.user).role != 'buyer':
        return redirect('dashboard')

    produce_list = Produce.objects.select_related('farmer').all()
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            produce = order.produce
            if order.qty > produce.qty:
                messages.error(request, "Not enough stock!")
            else:
                order.buyer = request.user
                order.total = order.qty * produce.price
                produce.qty -= order.qty
                produce.save()
                order.save()
                messages.success(request, "Order placed!")
                return redirect('buyer_panel')
    else:
        form = OrderForm()

    orders = Order.objects.filter(buyer=request.user).select_related('produce__farmer')
    return render(request, 'buyer.html', {
        'produce_list': produce_list, 'form': form, 'orders': orders
    })

# @login_required
# def admin_panel(request):
#     profile = Profile.objects.get(user=request.user)
#     # Allow only superuser OR a special admin user (you can restrict further)
#     if not request.user.is_superuser:
#         return redirect('dashboard')

#     # Handle User Approval
#     if request.method == 'POST' and 'approve_user' in request.POST:
#         user_id = request.POST['approve_user']
#         profile_to_approve = get_object_or_404(Profile, user_id=user_id, approved=False)
#         profile_to_approve.approved = True
#         profile_to_approve.save()
#         messages.success(request, f"Approved: {profile_to_approve.user.username}")
#         return redirect('admin_panel')

#     # Handle Broadcast Message
#     if request.method == 'POST' and 'title' in request.POST:
#         msg_form = MessageForm(request.POST)
#         if msg_form.is_valid():
#             msg_form.save()
#             messages.success(request, "Message sent to all users!")
#             return redirect('admin_panel')
#     else:
#         msg_form = MessageForm()

#     # Data for template
#     pending = Profile.objects.filter(approved=False).select_related('user')
#     messages_all = Message.objects.all().order_by('-sent_at')

#     return render(request, 'admin.html', {
#         'pending': pending,
#         'messages': messages_all,
#         'msg_form': msg_form
#     })

@login_required
def admin_panel(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    # Handle User Approval
    if request.method == 'POST' and 'approve_user' in request.POST:
        user_id = request.POST['approve_user']
        profile_to_approve = get_object_or_404(Profile, user_id=user_id, approved=False)
        profile_to_approve.approved = True
        profile_to_approve.save()
        messages.success(request, f"Approved: {profile_to_approve.user.username}")
        return redirect('admin_panel')

        
        # Handle Broadcast Message
    if request.method == 'POST' and 'title' in request.POST:
        msg_form = MessageForm(request.POST)
        if msg_form.is_valid():
            msg_form.save()
            messages.success(request, "Message sent to all users!")
            return redirect('admin_panel')
    else:
        msg_form = MessageForm()
    

    # Data for template
    pending = Profile.objects.filter(approved=False).select_related('user')
    messages_all = Message.objects.all().order_by('-sent_at')

    return render(request, 'admin.html', {
        'pending': pending,
        'messages': messages_all,
        'msg_form': msg_form
    })