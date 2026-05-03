from app import db
from flask_login import UserMixin
from datetime import datetime

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(50), default='client')
    name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    
    cars = db.relationship('Car', backref='owner', lazy=True)
    orders = db.relationship('Order', backref='customer', lazy=True)
    repairs = db.relationship('Repair', foreign_keys='Repair.user_id', backref='client', lazy=True)
    repairs_as_employee = db.relationship('Repair', foreign_keys='Repair.employee_id', backref='employee', lazy=True)

class Car(db.Model):
    __tablename__ = 'cars'
    
    id = db.Column(db.Integer, primary_key=True)
    vin = db.Column(db.String(50), unique=True)
    model = db.Column(db.String(100))
    year = db.Column(db.Integer)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    repairs = db.relationship('Repair', backref='car', lazy=True)

# ========== НОВАЯ МОДЕЛЬ: ПОСТАВЩИКИ ==========
class Supplier(db.Model):
    __tablename__ = 'suppliers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    contact_person = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    address = db.Column(db.String(300))
    delivery_days = db.Column(db.Integer, default=7)  # дней доставки "под заказ"
    
    parts = db.relationship('Part', backref='supplier', lazy=True)

class Part(db.Model):
    __tablename__ = 'parts'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    article = db.Column(db.String(100), unique=True)
    price = db.Column(db.Float, default=0)
    stock = db.Column(db.Integer, default=0)
    compatible_models = db.Column(db.String(500))
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'))  # СВЯЗЬ С ПОСТАВЩИКОМ
    preorder_delivery_days = db.Column(db.Integer, default=7)  # срок под заказ

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    part_id = db.Column(db.Integer, db.ForeignKey('parts.id'))
    quantity = db.Column(db.Integer, default=1)
    status = db.Column(db.String(50), default='новый')
    is_preorder = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    part = db.relationship('Part')

# ========== НОВАЯ МОДЕЛЬ: СКЛАДСКАЯ ИСТОРИЯ ==========
class StockMovement(db.Model):
    __tablename__ = 'stock_movements'
    
    id = db.Column(db.Integer, primary_key=True)
    part_id = db.Column(db.Integer, db.ForeignKey('parts.id'))
    movement_type = db.Column(db.String(50))  # 'приход' / 'расход' / 'корректировка'
    quantity = db.Column(db.Integer)
    reason = db.Column(db.String(200))  # 'заказ клиента', 'поставка от поставщика' и т.д.
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))  # кто сделал операцию
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    part = db.relationship('Part')
    user = db.relationship('User')

class Repair(db.Model):
    __tablename__ = 'repairs'
    
    id = db.Column(db.Integer, primary_key=True)
    car_id = db.Column(db.Integer, db.ForeignKey('cars.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    employee_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    description = db.Column(db.Text)
    status = db.Column(db.String(50), default='принят')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    parts = db.relationship('RepairPart', backref='repair', lazy=True, cascade='all, delete-orphan')

# ========== НОВАЯ МОДЕЛЬ: ЗАПЧАСТИ В РЕМОНТЕ ==========
class RepairPart(db.Model):
    __tablename__ = 'repair_parts'
    
    id = db.Column(db.Integer, primary_key=True)
    repair_id = db.Column(db.Integer, db.ForeignKey('repairs.id'))
    part_id = db.Column(db.Integer, db.ForeignKey('parts.id'))
    quantity = db.Column(db.Integer, default=1)
    price_at_moment = db.Column(db.Float)  # цена на момент ремонта
    
    part = db.relationship('Part')

# ========== НОВАЯ МОДЕЛЬ: АКЦИИ И СКИДКИ ==========
class Promotion(db.Model):
    __tablename__ = 'promotions'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    discount_percent = db.Column(db.Integer, default=0)
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)