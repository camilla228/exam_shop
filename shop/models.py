from django.db import models
from django.contrib.auth.models import User
# Create your models here.
from decimal import Decimal

class Supplier(models.Model):
    """Поставщик"""
    name = models.CharField(max_length=100, verbose_name="Название поставщика")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Поставщик"
        verbose_name_plural = "Поставщики"
# ------------------------------------------------------
# 1. КАТЕГОРИЯ (справочник)
# ------------------------------------------------------
class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")
    
    def __str__(self):
        return self.name


# ------------------------------------------------------
# 2. ТОВАР (главная сущность)
# ------------------------------------------------------
class Product(models.Model):
    # Артикул — уникальный идентификатор товара
    article = models.CharField(
        max_length=20, 
        unique=True, 
        blank=True, 
        null=True,
        verbose_name="Артикул"
    )
    
    name = models.CharField(max_length=200, verbose_name="Название товара")
    description = models.TextField(blank=True, verbose_name="Описание товара")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    discount = models.IntegerField(default=0, verbose_name="Скидка %")
    stock_quantity = models.IntegerField(default=0, verbose_name="Кол-во на складе")
    photo = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="Фото")
    
    # Связи
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Категория")
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Поставщик")
    
    @property
    def final_price(self):
        from decimal import Decimal
        return self.price * (1 - Decimal(self.discount) / 100)
    
    def __str__(self):
        return f"{self.article} - {self.name}" if self.article else self.name
    
    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"


# ------------------------------------------------------
# 3. ЗАКАЗ
# ------------------------------------------------------
class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('done', 'Выполнен'),
        ('cancelled', 'Отменён'),
    ]
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Товар")
    customer = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Клиент")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата заказа")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name="Статус")
    
    def __str__(self):
        return f"Заказ {self.id} - {self.product.name}"
    
class PickupPoint(models.Model):
    """Пункт выдачи заказов"""
    number = models.IntegerField(verbose_name="Номер пункта")
    address = models.CharField(max_length=300, verbose_name="Адрес")
    
    def __str__(self):
        return self.address
    
    class Meta:
        verbose_name = "Пункт выдачи"
        verbose_name_plural = "Пункты выдачи"