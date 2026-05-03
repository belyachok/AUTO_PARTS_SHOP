from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import User, Part, Order, Repair, Supplier, StockMovement, Promotion
from app.decorators import role_required
from app.services.reports import export_orders_to_excel, export_repairs_to_excel

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin')
@login_required
@role_required('admin')
def admin_panel():
    users = User.query.all()
    parts = Part.query.all()
    orders = Order.query.all()
    repairs = Repair.query.all()
    return render_template('admin_panel.html', users=users, parts=parts, orders=orders, repairs=repairs)

@admin_bp.route('/admin/add_part', methods=['POST'])
@login_required
@role_required('admin')
def add_part():
    name = request.form['name']
    article = request.form['article']
    price = float(request.form['price'])
    stock = int(request.form['stock'])
    compatible_models = request.form['compatible_models']
    
    part = Part(name=name, article=article, price=price, stock=stock, compatible_models=compatible_models)
    db.session.add(part)
    db.session.commit()
    flash('Запчасть добавлена')
    return redirect(url_for('admin.admin_panel'))

@admin_bp.route('/admin/delete_part/<int:part_id>')
@login_required
@role_required('admin')
def delete_part(part_id):
    part = Part.query.get(part_id)
    if part:
        db.session.delete(part)
        db.session.commit()
    return redirect(url_for('admin.admin_panel'))

# ========== УПРАВЛЕНИЕ ПОСТАВЩИКАМИ ==========
@admin_bp.route('/admin/suppliers')
@login_required
@role_required('admin')
def suppliers():
    suppliers = Supplier.query.all()
    return render_template('admin_suppliers.html', suppliers=suppliers)

@admin_bp.route('/admin/add_supplier', methods=['POST'])
@login_required
@role_required('admin')
def add_supplier():
    supplier = Supplier(
        name=request.form['name'],
        contact_person=request.form['contact_person'],
        phone=request.form['phone'],
        email=request.form['email'],
        address=request.form.get('address', ''),
        delivery_days=int(request.form.get('delivery_days', 7))
    )
    db.session.add(supplier)
    db.session.commit()
    flash('Поставщик добавлен')
    return redirect(url_for('admin.suppliers'))

# ========== СКЛАДСКОЙ УЧЁТ ==========
@admin_bp.route('/admin/stock_movements')
@login_required
@role_required('admin')
def stock_movements():
    movements = StockMovement.query.order_by(StockMovement.created_at.desc()).all()
    parts = Part.query.all()
    return render_template('admin_stock.html', movements=movements, parts=parts)

@admin_bp.route('/admin/add_stock_movement', methods=['POST'])
@login_required
@role_required('admin')
def add_stock_movement():
    part_id = request.form['part_id']
    movement_type = request.form['movement_type']
    quantity = int(request.form['quantity'])
    reason = request.form['reason']
    
    part = Part.query.get(part_id)
    if part:
        if movement_type == 'приход':
            part.stock += quantity
        elif movement_type == 'расход':
            part.stock -= quantity
        
        movement = StockMovement(
            part_id=part_id,
            movement_type=movement_type,
            quantity=quantity,
            reason=reason,
            user_id=current_user.id
        )
        db.session.add(movement)
        db.session.commit()
        flash('Движение запчасти зафиксировано')
    
    return redirect(url_for('admin.stock_movements'))

# ========== УПРАВЛЕНИЕ АКЦИЯМИ ==========
@admin_bp.route('/admin/promotions')
@login_required
@role_required('admin')
def promotions():
    promotions = Promotion.query.all()
    return render_template('admin_promotions.html', promotions=promotions)

@admin_bp.route('/admin/add_promotion', methods=['POST'])
@login_required
@role_required('admin')
def add_promotion():
    from datetime import datetime
    promo = Promotion(
        name=request.form['name'],
        discount_percent=int(request.form['discount_percent']),
        start_date=datetime.strptime(request.form['start_date'], '%Y-%m-%d'),
        end_date=datetime.strptime(request.form['end_date'], '%Y-%m-%d'),
        is_active=True
    )
    db.session.add(promo)
    db.session.commit()
    flash('Акция добавлена')
    return redirect(url_for('admin.promotions'))

@admin_bp.route('/admin/toggle_promotion/<int:promo_id>')
@login_required
@role_required('admin')
def toggle_promotion(promo_id):
    promo = Promotion.query.get(promo_id)
    if promo:
        promo.is_active = not promo.is_active
        db.session.commit()
    return redirect(url_for('admin.promotions'))

# ========== ЭКСПОРТ ОТЧЁТОВ ==========
@admin_bp.route('/admin/export_orders')
@login_required
@role_required('admin')
def export_orders():
    return export_orders_to_excel()

@admin_bp.route('/admin/export_repairs')
@login_required
@role_required('admin')
def export_repairs():
    return export_repairs_to_excel()