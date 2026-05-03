import io
from datetime import datetime
from flask import send_file
from app import db
from app.models import Order, Repair, Part

def export_orders_to_excel():
    """Экспорт заказов в Excel"""
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        print("Установите openpyxl: pip install openpyxl")
        return None
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Заказы"
    
    # Заголовки
    headers = ['ID', 'Клиент', 'Email', 'Запчасть', 'Артикул', 'Кол-во', 'Статус', 'Тип', 'Дата']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.font = Font(color="FFFFFF", bold=True)
    
    # Данные
    orders = Order.query.all()
    for row, order in enumerate(orders, 2):
        ws.cell(row=row, column=1, value=order.id)
        ws.cell(row=row, column=2, value=order.customer.name if order.customer else '-')
        ws.cell(row=row, column=3, value=order.customer.email if order.customer else '-')
        ws.cell(row=row, column=4, value=order.part.name if order.part else '-')
        ws.cell(row=row, column=5, value=order.part.article if order.part else '-')
        ws.cell(row=row, column=6, value=order.quantity)
        ws.cell(row=row, column=7, value=order.status)
        ws.cell(row=row, column=8, value='под заказ' if order.is_preorder else 'в наличии')
        ws.cell(row=row, column=9, value=order.created_at.strftime('%d.%m.%Y %H:%M'))
    
    # Автоширина колонок
    for col in ws.columns:
        max_length = 0
        col_letter = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 30)
        ws.column_dimensions[col_letter].width = adjusted_width
    
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return send_file(output, as_attachment=True, download_name=f'orders_{datetime.now().strftime("%Y%m%d")}.xlsx', 
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

def export_repairs_to_excel():
    """Экспорт ремонтов в Excel"""
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill
    except ImportError:
        return None
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Ремонты"
    
    headers = ['ID', 'Клиент', 'Автомобиль', 'VIN', 'Описание', 'Статус', 'Дата']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.font = Font(color="FFFFFF", bold=True)
    
    repairs = Repair.query.all()
    for row, repair in enumerate(repairs, 2):
        ws.cell(row=row, column=1, value=repair.id)
        ws.cell(row=row, column=2, value=repair.client.name if repair.client else '-')
        ws.cell(row=row, column=3, value=repair.car.model if repair.car else '-')
        ws.cell(row=row, column=4, value=repair.car.vin if repair.car else '-')
        ws.cell(row=row, column=5, value=repair.description)
        ws.cell(row=row, column=6, value=repair.status)
        ws.cell(row=row, column=7, value=repair.created_at.strftime('%d.%m.%Y'))
    
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return send_file(output, as_attachment=True, download_name=f'repairs_{datetime.now().strftime("%Y%m%d")}.xlsx',
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')