def global_context(request):
    from products.models import Product
    from django.db.models import F

    context = {
        'logo_name': 'Invento',
        'low_stock_count': 0
    }

    if request.user.is_authenticated:
        try:
            # Low stock means quantity < minimum_stock_level
            context['low_stock_count'] = Product.objects.filter(quantity__lt=F('minimum_stock_level')).count()
        except Exception:
            pass

    return context
