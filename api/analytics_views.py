"""
Analytics and report export for admin.
Blueprint Section 13: Admin & Business Analytics Platform.
"""
from django.utils import timezone
from django.db.models import Sum, Count
from django.http import HttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from datetime import timedelta

from api.v1.permissions import IsDashboardAdmin
from orders.models import Order
from store.models import Product


@api_view(['GET'])
@permission_classes([IsDashboardAdmin])
def admin_analytics_sales(request):
    """
    Sales analytics: revenue, order counts by period.
    Query params: period=7|30|90 (days).
    """
    period = int(request.GET.get('period', 30))
    period = min(max(period, 7), 365)
    since = timezone.now() - timedelta(days=period)

    orders = Order.objects.filter(is_ordered=True, created_at__gte=since)
    total_revenue = orders.aggregate(s=Sum('order_total'))['s'] or 0
    total_orders = orders.count()

    # Daily breakdown (last N days)
    from django.db.models.functions import TruncDate
    daily = (
        orders.annotate(day=TruncDate('created_at'))
        .values('day')
        .annotate(revenue=Sum('order_total'), count=Count('id'))
        .order_by('day')
    )
    return Response({
        'period_days': period,
        'total_revenue': float(total_revenue),
        'total_orders': total_orders,
        'daily': list(daily),
    })


@api_view(['GET'])
@permission_classes([IsDashboardAdmin])
def admin_analytics_export_pdf(request):
    """Export sales summary as PDF."""
    period = int(request.GET.get('period', 30))
    since = timezone.now() - timedelta(days=period)
    orders = Order.objects.filter(is_ordered=True, created_at__gte=since)
    total_revenue = orders.aggregate(s=Sum('order_total'))['s'] or 0
    total_orders = orders.count()

    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from io import BytesIO

    buf = BytesIO()
    p = canvas.Canvas(buf, pagesize=letter)
    p.setFont("Helvetica-Bold", 16)
    p.drawString(72, 750, "Libaaz Sales Report")
    p.setFont("Helvetica", 12)
    p.drawString(72, 720, f"Period: Last {period} days")
    p.drawString(72, 700, f"Total Orders: {total_orders}")
    p.drawString(72, 680, f"Total Revenue: Rs {total_revenue:,.0f}")
    p.save()
    buf.seek(0)

    resp = HttpResponse(buf.read(), content_type='application/pdf')
    resp['Content-Disposition'] = f'attachment; filename="libaaz_sales_report_{period}d.pdf"'
    return resp


@api_view(['GET'])
@permission_classes([IsDashboardAdmin])
def admin_analytics_export_excel(request):
    """Export orders as Excel."""
    period = int(request.GET.get('period', 30))
    since = timezone.now() - timedelta(days=period)
    orders = Order.objects.filter(is_ordered=True, created_at__gte=since).order_by('-created_at')[:1000]

    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
    except ImportError:
        return Response({'error': 'openpyxl not installed'}, status=500)

    wb = Workbook()
    ws = wb.active
    ws.title = "Orders"
    ws.append(["Order #", "Date", "Customer", "Email", "Total", "Status"])
    for row in ws.iter_rows(min_row=1, max_row=1):
        for cell in row:
            cell.font = Font(bold=True)

    for o in orders:
        ws.append([
            o.order_number,
            o.created_at.strftime("%Y-%m-%d %H:%M") if o.created_at else "",
            o.full_name(),
            o.email,
            o.order_total,
            o.status,
        ])

    from io import BytesIO
    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)

    resp = HttpResponse(buf.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    resp['Content-Disposition'] = f'attachment; filename="libaaz_orders_{period}d.xlsx"'
    return resp
