from django.urls import path
from .views import reports_home, export_report_csv, export_report_pdf

urlpatterns = [
    path('', reports_home, name='reports_home'),
    path('csv/<str:report_type>/', export_report_csv, name='export_report_csv'),
    path('pdf/<str:report_type>/', export_report_pdf, name='export_report_pdf'),
]
