import openpyxl
from django.core.management.base import BaseCommand
from shop.models import Category, Product, PickupPoint

class Command(BaseCommand):
    help = 'Импорт данных из Excel'

    def handle(self, *args, **kwargs):
        
        # ============================================================
        # 1. Импорт категорий (из файла товар.xlsx)
        # ============================================================
        self.stdout.write("Импорт категорий...")
        wb = openpyxl.load_workbook('Tovar.xlsx')
        ws = wb.active
        
        categories = set()
        for row in ws.iter_rows(min_row=2, values_only=True):
            category_name = row[6]  # Категория товара - колонка G
            if category_name:
                categories.add(category_name)
        
        for cat_name in categories:
            obj, created = Category.objects.get_or_create(name=cat_name)
            if created:
                self.stdout.write(f"  + Добавлена категория: {cat_name}")
        
                # ============================================================
        # 2. Импорт пунктов выдачи (из файла пункты выдачи.xlsx)
        # ============================================================
        self.stdout.write("Импорт пунктов выдачи...")
        
        try:
            wb = openpyxl.load_workbook('Пункты выдачи_import.xlsx')
            ws = wb.active
            
            row_count = 0
            for row in ws.iter_rows(min_row=2, values_only=True):
                # В файле один столбец — адрес
                if len(row) >= 1 and row[0]:
                    address = row[0]
                    # Номер пункта = номер строки в файле
                    number = row_count + 1
                    
                    obj, created = PickupPoint.objects.get_or_create(
                        number=number,
                        defaults={'address': address}
                    )
                    if created:
                        self.stdout.write(f"  + Добавлен пункт выдачи №{number}: {address[:50]}...")
                row_count += 1
                
            self.stdout.write(f"  Всего обработано строк: {row_count}")
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Ошибка при импорте пунктов выдачи: {e}"))
                # ============================================================
        # 3. Импорт товаров (из файла товар.xlsx)
        # ============================================================
        self.stdout.write("Импорт товаров...")
        wb = openpyxl.load_workbook('Tovar.xlsx')
        ws = wb.active
        
        row_count = 0
        for row in ws.iter_rows(min_row=2, values_only=True):
            row_count += 1
            name = row[1]         # Наименование
            price = row[3]        # Цена
            discount = row[7] if row[7] is not None else 0  # Скидка
            stock = row[8] if row[8] is not None else 0    # Количество
            description = row[9] if row[9] is not None else ""  # Описание
            category_name = row[6]  # Категория
            
            if not name:
                continue
            
            # Получаем категорию
            try:
                category = Category.objects.get(name=category_name)
            except Category.DoesNotExist:
                self.stdout.write(f"  ! Категория '{category_name}' не найдена, пропускаем товар '{name}'")
                continue
            
            # Создаём товар (без article, используем name как уникальный)
            obj, created = Product.objects.get_or_create(
                name=name,
                defaults={
                    'price': price,
                    'discount': discount,
                    'stock_quantity': stock,
                    'description': description,
                    'category': category,
                }
            )
            if created:
                self.stdout.write(f"  + Добавлен товар: {name}")
            else:
                # Обновляем существующий
                obj.price = price
                obj.discount = discount
                obj.stock_quantity = stock
                obj.description = description
                obj.category = category
                obj.save()
                self.stdout.write(f"  ~ Обновлён товар: {name}")
        
        self.stdout.write(f"  Всего обработано строк: {row_count}")