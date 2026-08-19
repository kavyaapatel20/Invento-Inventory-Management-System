from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from accounts.decorators import staff_or_admin_required
from .models import Purchase
from .forms import PurchaseForm
from products.models import Product

@login_required
@staff_or_admin_required
def purchase_list(request):
    query = request.GET.get('q', '')
    purchases = Purchase.objects.all().select_related('product', 'supplier').order_by('-date')
    if query:
        purchases = purchases.filter(
            product__name__icontains=query
        ) | purchases.filter(
            supplier__name__icontains=query
        )
    return render(request, 'purchases/purchase_list.html', {'purchases': purchases, 'query': query})

@login_required
@staff_or_admin_required
def purchase_create(request):
    if request.method == 'POST':
        form = PurchaseForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    purchase = form.save(commit=False)
                    purchase.save()
                    
                    # Increment stock
                    product = purchase.product
                    product.quantity += purchase.quantity
                    product.save()
                    
                messages.success(request, f"Successfully purchased {purchase.quantity} unit(s) of {product.name}!")
                return redirect('purchase_list')
            except Exception as e:
                messages.error(request, f"Failed to record purchase: {str(e)}")
    else:
        initial = {}
        product_id = request.GET.get('product')
        if product_id:
            try:
                product = Product.objects.get(pk=product_id)
                initial['product'] = product
                initial['price'] = product.purchase_price
                initial['supplier'] = product.supplier
            except Product.DoesNotExist:
                pass
        form = PurchaseForm(initial=initial)
        
    return render(request, 'purchases/purchase_form.html', {'form': form})
