from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.decorators import manager_or_admin_required, staff_or_admin_required
from django.db.models import F
from .models import Product
from .forms import ProductForm

@login_required
@manager_or_admin_required
def product_list(request):
    products = Product.objects.all().select_related('category', 'supplier').order_by('-created_at')
    return render(request, 'products/product_list.html', {'products': products})

@login_required
@manager_or_admin_required
def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related('category', 'supplier'), pk=pk)
    # Get recent transactions
    purchases = product.purchases.all().order_by('-date')[:5]
    sales = product.sales.all().order_by('-date')[:5]
    
    context = {
        'product': product,
        'purchases': purchases,
        'sales': sales
    }
    return render(request, 'products/product_detail.html', context)

@login_required
@manager_or_admin_required
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Product created successfully!")
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'products/product_form.html', {'form': form, 'title': 'Add Product'})

@login_required
@manager_or_admin_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully!")
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'products/product_form.html', {'form': form, 'title': 'Edit Product'})

@login_required
@manager_or_admin_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, "Product deleted successfully!")
        return redirect('product_list')
    return render(request, 'products/product_confirm_delete.html', {'product': product})

@login_required
@staff_or_admin_required
def inventory_status(request):
    products = Product.objects.all().select_related('category', 'supplier').order_by('-created_at')
    show_low_stock = request.GET.get('low_stock', '') == 'true'
    
    if show_low_stock:
        products = products.filter(quantity__lt=F('minimum_stock_level'))
        
    return render(request, 'products/inventory_status.html', {
        'products': products,
        'show_low_stock': show_low_stock
    })

