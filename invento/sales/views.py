from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from accounts.decorators import staff_or_admin_required
from .models import Sale
from .forms import SaleForm
from products.models import Product

@login_required
@staff_or_admin_required
def sales_list(request):
    query = request.GET.get('q', '')
    sales = Sale.objects.all().select_related('product').order_by('-date')
    if query:
        sales = sales.filter(product__name__icontains=query)
    return render(request, 'sales/sales_list.html', {'sales': sales, 'query': query})

@login_required
@staff_or_admin_required
def sale_create(request):
    if request.method == 'POST':
        form = SaleForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    sale = form.save(commit=False)
                    
                    # Concurrency-safe row locking to prevent double-selling
                    product = Product.objects.select_for_update().get(pk=sale.product.pk)
                    
                    # Safety check in case stock level changed between form render and form submission
                    if product.quantity < sale.quantity:
                        form.add_error('quantity', f"Stock level has changed. Only {product.quantity} units are available.")
                        return render(request, 'sales/sale_form.html', {'form': form})
                        
                    sale.save()
                    
                    # Decrement stock
                    product.quantity -= sale.quantity
                    product.save()
                    
                messages.success(request, f"Successfully recorded sale of {sale.quantity} unit(s) of {product.name}!")
                return redirect('sales_list')
            except Exception as e:
                messages.error(request, f"Failed to record sale: {str(e)}")
    else:
        initial = {}
        product_id = request.GET.get('product')
        if product_id:
            try:
                product = Product.objects.get(pk=product_id)
                initial['product'] = product
                initial['price'] = product.selling_price
            except Product.DoesNotExist:
                pass
        form = SaleForm(initial=initial)
        
    return render(request, 'sales/sale_form.html', {'form': form})
