from app import db
from app.models import User, Part, Supplier

def create_admin():
    admin = User.query.filter_by(role='admin').first()
    if not admin:
        admin = User(
            email='admin@auto.ru',
            password='admin123',
            role='admin',
            name='Администратор',
            phone='+70000000000'
        )
        db.session.add(admin)
        db.session.commit()
        print('✅ Админ создан: admin@auto.ru / admin123')

def create_sample_suppliers():
    if Supplier.query.count() == 0:
        suppliers = [
            Supplier(name='ООО "АвтоКомплект"', contact_person='Иванов И.И.', phone='+7-800-111-22-33', 
                     email='info@avtokomplekt.ru', delivery_days=7),
            Supplier(name='ЗАО "Запчасти-Сервис"', contact_person='Петров П.П.', phone='+7-800-444-55-66',
                     email='sales@zp-service.ru', delivery_days=10),
            Supplier(name='ИП "АвтоМир"', contact_person='Сидоров С.С.', phone='+7-800-777-88-99',
                     email='auto_mir@mail.ru', delivery_days=5),
        ]
        for s in suppliers:
            db.session.add(s)
        db.session.commit()
        print('✅ Добавлены тестовые поставщики')

def create_sample_parts():
    if Part.query.count() == 0:
        suppliers = Supplier.query.all()
        parts = [
            Part(name='Фильтр масляный', article='2101-1012005', price=350, stock=10, 
                 compatible_models='Granta,Kalina', supplier_id=suppliers[0].id if suppliers else None, preorder_delivery_days=5),
            Part(name='Тормозные колодки передние', article='2190-3501080', price=1200, stock=0, 
                 compatible_models='Vesta,Granta', supplier_id=suppliers[0].id if suppliers else None, preorder_delivery_days=7),
            Part(name='Ремень ГРМ', article='2112-1006040', price=850, stock=5, 
                 compatible_models='Priora,Kalina', supplier_id=suppliers[1].id if suppliers else None, preorder_delivery_days=10),
            Part(name='Амортизатор передний', article='2190-2905002', price=3200, stock=0, 
                 compatible_models='Vesta', supplier_id=suppliers[2].id if suppliers else None, preorder_delivery_days=5),
            Part(name='Лампа ближнего света', article='2110-3712011', price=250, stock=20, 
                 compatible_models='Все модели', supplier_id=suppliers[0].id if suppliers else None, preorder_delivery_days=3),
        ]
        for p in parts:
            db.session.add(p)
        db.session.commit()
        print('✅ Добавлены тестовые запчасти с привязкой к поставщикам')