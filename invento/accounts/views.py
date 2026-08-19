import json
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, F
from django.db.models.functions import TruncMonth
from django.utils import timezone
from datetime import timedelta

from .forms import LoginForm
from categories.models import Category
from suppliers.models import Supplier
from products.models import Product
from purchases.models import Purchase
from sales.models import Sale

def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing.html')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('landing')

@login_required
def dashboard_view(request):
    # Metrics
    total_products = Product.objects.count()
    total_categories = Category.objects.count()
    total_suppliers = Supplier.objects.count()
    total_purchases = Purchase.objects.count()
    total_sales = Sale.objects.count()
    low_stock_products = Product.objects.filter(quantity__lt=F('minimum_stock_level')).count()

    # Recent Activity
    recent_purchases = Purchase.objects.all().order_by('-date')[:5]
    recent_sales = Sale.objects.all().order_by('-date')[:5]

    # Chart Data: Monthly Sales & Purchases for the last 6 months
    six_months_ago = timezone.now() - timedelta(days=180)
    
    # Sales by month
    monthly_sales = Sale.objects.filter(date__gte=six_months_ago)\
        .annotate(month=TruncMonth('date'))\
        .values('month')\
        .annotate(total=Sum(F('quantity') * F('price')))\
        .order_by('month')

    # Purchases by month
    monthly_purchases = Purchase.objects.filter(date__gte=six_months_ago)\
        .annotate(month=TruncMonth('date'))\
        .values('month')\
        .annotate(total=Sum(F('quantity') * F('price')))\
        .order_by('month')

    # Stock distribution by category
    category_stock = Product.objects.values('category__name')\
        .annotate(total_stock=Sum('quantity'))\
        .order_by('-total_stock')[:5]

    # Format chart data
    sales_labels = []
    sales_data = []
    for entry in monthly_sales:
        if entry['month']:
            sales_labels.append(entry['month'].strftime('%b %Y'))
            sales_data.append(float(entry['total'] or 0))

    purchase_labels = []
    purchase_data = []
    for entry in monthly_purchases:
        if entry['month']:
            purchase_labels.append(entry['month'].strftime('%b %Y'))
            purchase_data.append(float(entry['total'] or 0))

    category_labels = []
    category_data = []
    for entry in category_stock:
        if entry['category__name']:
            category_labels.append(entry['category__name'])
            category_data.append(entry['total_stock'] or 0)

    # Fallback to current month if no data exists yet
    if not sales_labels:
        sales_labels = [timezone.now().strftime('%b %Y')]
        sales_data = [0]
    if not purchase_labels:
        purchase_labels = [timezone.now().strftime('%b %Y')]
        purchase_data = [0]
    if not category_labels:
        category_labels = ["No Data"]
        category_data = [0]

    context = {
        'total_products': total_products,
        'total_categories': total_categories,
        'total_suppliers': total_suppliers,
        'total_purchases': total_purchases,
        'total_sales': total_sales,
        'low_stock_products': low_stock_products,
        'recent_purchases': recent_purchases,
        'recent_sales': recent_sales,
        # Chart JSON fields
        'sales_labels_json': json.dumps(sales_labels),
        'sales_data_json': json.dumps(sales_data),
        'purchase_labels_json': json.dumps(purchase_labels),
        'purchase_data_json': json.dumps(purchase_data),
        'category_labels_json': json.dumps(category_labels),
        'category_data_json': json.dumps(category_data),
    }
    return render(request, 'dashboard.html', context)
