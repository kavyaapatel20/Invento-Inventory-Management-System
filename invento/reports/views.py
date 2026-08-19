import csv
from io import BytesIO
from django.shortcuts import render
from django.http import HttpResponse
from django.template.loader import get_template
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.utils import timezone
from xhtml2pdf import pisa

from accounts.decorators import manager_or_admin_required
from products.models import Product
from purchases.models import Purchase
from sales.models import Sale

@login_required
@manager_or_admin_required
def reports_home(request):
    return render(request, 'reports/reports_home.html')

def get_report_data(report_type):
    data = {}
    now = timezone.now()
    
    if report_type == 'products':
        data['title'] = "Product Catalog Report"
        data['headers'] = ['ID', 'Name', 'Category', 'Supplier', 'Purchase Price', 'Selling Price', 'Quantity', 'Safety Stock']
        queryset = Product.objects.all().select_related('category', 'supplier')
        data['rows'] = [
            [p.id, p.name, p.category.name, p.supplier.name, f"₹{p.purchase_price}", f"₹{p.selling_price}", p.quantity, p.minimum_stock_level]
            for p in queryset
        ]
        data['raw_queryset'] = queryset
        
    elif report_type == 'stock':
        data['title'] = "Stock Status Report"
        data['headers'] = ['Product Name', 'Current Stock', 'Safety Level', 'Status']
        queryset = Product.objects.all()
        rows = []
        for p in queryset:
            status = "In Stock"
            if p.quantity == 0:
                status = "Out of Stock"
            elif p.is_low_stock():
                status = "Low Stock"
            rows.append([p.name, p.quantity, p.minimum_stock_level, status])
        data['rows'] = rows
        data['raw_queryset'] = queryset
        
    elif report_type == 'purchases':
        data['title'] = "Purchase History Report"
        data['headers'] = ['Date', 'Product', 'Supplier', 'Quantity', 'Price', 'Total Expense']
        queryset = Purchase.objects.all().select_related('product', 'supplier').order_by('-date')
        data['rows'] = [
            [p.date.strftime('%Y-%m-%d %H:%M'), p.product.name, p.supplier.name, p.quantity, f"₹{p.price}", f"₹{p.total_cost()}"]
            for p in queryset
        ]
        data['raw_queryset'] = queryset
        
    elif report_type == 'sales':
        data['title'] = "Sales Revenue Report"
        data['headers'] = ['Date', 'Product', 'Quantity', 'Price', 'Total Revenue']
        queryset = Sale.objects.all().select_related('product').order_by('-date')
        data['rows'] = [
            [s.date.strftime('%Y-%m-%d %H:%M'), s.product.name, s.quantity, f"₹{s.price}", f"₹{s.total_revenue()}"]
            for s in queryset
        ]
        data['raw_queryset'] = queryset
        
    elif report_type == 'low_stock':
        data['title'] = "Low Stock Alert Report"
        data['headers'] = ['Product Name', 'Category', 'Current Stock', 'Minimum Required']
        queryset = Product.objects.filter(quantity__lt=F('minimum_stock_level')).select_related('category')
        data['rows'] = [
            [p.name, p.category.name, p.quantity, p.minimum_stock_level]
            for p in queryset
        ]
        data['raw_queryset'] = queryset
        
    data['generated_at'] = now.strftime('%d %b %Y at %H:%M')
    return data

@login_required
@manager_or_admin_required
def export_report_csv(request, report_type):
    data = get_report_data(report_type)
    if not data:
        return HttpResponse("Invalid report type", status=400)
        
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{report_type}_report_{timezone.now().strftime("%Y%m%d")}.csv"'
    
    writer = csv.writer(response)
    writer.writerow([data['title']])
    writer.writerow([f"Generated on {data['generated_at']}"])
    writer.writerow([])
    writer.writerow(data['headers'])
    
    for row in data['rows']:
        writer.writerow(row)
        
    return response

@login_required
@manager_or_admin_required
def export_report_pdf(request, report_type):
    data = get_report_data(report_type)
    if not data:
        return HttpResponse("Invalid report type", status=400)
        
    template = get_template('reports/pdf_template.html')
    html = template.render(data)
    
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("utf-8")), result)
    
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{report_type}_report_{timezone.now().strftime("%Y%m%d")}.pdf"'
        return response
        
    return HttpResponse("PDF generation failed due to formatting errors.", status=500)
