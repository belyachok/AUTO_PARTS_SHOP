from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Part, Order, Car, Repair

client_bp = Blueprint('client', __name__)

@client_bp.route('/catalog')
@login_required
def catalog():
    search = request.args.get('search', '')
    if search:
        parts = Part.query.filter(Part.name.contains(search) | Part.article.contains(search)).all()
    else:
        parts = Part.query.all()
    return render_template('catalog.html', parts=parts)

@client_bp.route('/add_to_cart/<int:part_id>')
@login_required
def add_to_cart(part_id):
    part = Part.query.get(part_id)
    if not part:
        flash('Запчасть не найдена')
        return redirect(url_for('client.catalog'))
    
    existing = Order.query.filter_by(user_id=current_user.id, part_id=part_id, status='новый').first()
    if existing:
        existing.quantity += 1
    else:
        order = Order(
            user_id=current_user.id,
            part_id=part_id,
            quantity=1,
            is_preorder=(part.stock == 0)
        )
        db.session.add(order)
    db.session.commit()
    flash('Добавлено в корзину')
    return redirect(url_for('client.catalog'))

@client_bp.route('/cart')
@login_required
def cart():
    orders = Order.query.filter_by(user_id=current_user.id, status='новый').all()
    total = sum(o.part.price * o.quantity for o in orders if o.part)
    return render_template('cart.html', orders=orders, total=total)

@client_bp.route('/checkout')
@login_required
def checkout():
    orders = Order.query.filter_by(user_id=current_user.id, status='новый').all()
    for order in orders:
        order.status = 'подтверждён'
    db.session.commit()
    flash('Заказ оформлен!')
    return redirect(url_for('client.orders'))

@client_bp.route('/orders')
@login_required
def orders():
    user_orders = Order.query.filter_by(user_id=current_user.id).filter(Order.status != 'новый').all()
    return render_template('orders.html', orders=user_orders)

@client_bp.route('/my_cars', methods=['GET', 'POST'])
@login_required
def my_cars():
    if request.method == 'POST':
        vin = request.form['vin']
        model = request.form['model']
        year = request.form['year']
        car = Car(vin=vin, model=model, year=year, user_id=current_user.id)
        db.session.add(car)
        db.session.commit()
        flash('Автомобиль добавлен')
        return redirect(url_for('client.my_cars'))
    
    cars = Car.query.filter_by(user_id=current_user.id).all()
    return render_template('my_cars.html', cars=cars)

@client_bp.route('/request_repair/<int:car_id>', methods=['POST'])
@login_required
def request_repair(car_id):
    car = Car.query.get(car_id)
    if not car or car.user_id != current_user.id:
        flash('Ошибка')
        return redirect(url_for('client.my_cars'))
    
    description = request.form['description']
    repair = Repair(
        car_id=car_id,
        user_id=current_user.id,
        description=description,
        status='принят'
    )
    db.session.add(repair)
    db.session.commit()
    flash('Заявка на гарантийный ремонт отправлена')
    return redirect(url_for('client.my_repairs'))

@client_bp.route('/my_repairs')
@login_required
def my_repairs():
    repairs = Repair.query.filter_by(user_id=current_user.id).all()
    return render_template('my_repairs.html', repairs=repairs)