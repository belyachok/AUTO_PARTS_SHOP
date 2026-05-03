from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models import Order, Repair
from app.decorators import role_required
from app.services.email import send_order_status_email, send_repair_status_email

employee_bp = Blueprint('employee', __name__)

@employee_bp.route('/employee/orders')
@login_required
@role_required('employee', 'admin')
def employee_orders():
    orders = Order.query.filter(Order.status != 'новый').all()
    return render_template('employee_orders.html', orders=orders)

@employee_bp.route('/employee/update_order/<int:order_id>')
@login_required
@role_required('employee', 'admin')
def update_order(order_id):
    order = Order.query.get(order_id)
    if order:
        old_status = order.status
        if order.status == 'подтверждён':
            order.status = 'отправлен'
        elif order.status == 'отправлен':
            order.status = 'получен'
        elif order.status == 'получен':
            order.status = 'закрыт'
        db.session.commit()
        
        # Отправляем уведомление при смене статуса
        if order.status != old_status and order.customer:
            send_order_status_email(order.customer.email, order.id, order.status)
    
    return redirect(url_for('employee.employee_orders'))

@employee_bp.route('/employee/repairs')
@login_required
@role_required('employee', 'admin')
def employee_repairs():
    repairs = Repair.query.all()
    return render_template('employee_repairs.html', repairs=repairs)

@employee_bp.route('/employee/update_repair/<int:repair_id>')
@login_required
@role_required('employee', 'admin')
def update_repair(repair_id):
    repair = Repair.query.get(repair_id)
    if repair:
        old_status = repair.status
        if repair.status == 'принят':
            repair.status = 'в работе'
        elif repair.status == 'в работе':
            repair.status = 'готов'
        elif repair.status == 'готов':
            repair.status = 'закрыт'
        db.session.commit()
        
        # Отправляем уведомление при смене статуса
        if repair.status != old_status and repair.client:
            send_repair_status_email(repair.client.email, repair.id, repair.status)
    
    return redirect(url_for('employee.employee_repairs'))

