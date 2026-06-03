from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Product
from .forms import ProductForm

# ============================================================
# 1. СПИСОК ТОВАРОВ (доступен всем: гостям, клиентам, админам)
# ============================================================

def product_list(request):
    """
    Эта функция показывает ВСЕ товары на главной странице.
    Доступна без авторизации (даже гость может смотреть).
    """
    # Достаём из базы данных все товары
    products = Product.objects.all()
    
    # Показываем шаблон product_list.html и передаём туда товары
    return render(request, 'shop/product_list.html', {'products': products})


# ============================================================
# 2. ДОБАВЛЕНИЕ ТОВАРА (только для администратора)
# ============================================================

@login_required  # ЕСЛИ НЕ ЗАЛОГИНЕН → ПЕРЕНАПРАВИТЬ НА СТРАНИЦУ ВХОДА
def product_create(request):
    """
    Эта функция добавляет новый товар.
    Доступна ТОЛЬКО администратору (is_superuser = True).
    """
    
    # Проверяем, является ли пользователь администратором
    if not request.user.is_superuser:
        # Если не админ → перенаправляем на главную страницу
        return redirect('product_list')
    
    # Создаём форму:
    # - Если пришли POST-данные (пользователь отправил форму) → заполняем форму
    # - Если это просто GET-запрос (пользователь открыл страницу) → создаём пустую форму
    form = ProductForm(request.POST or None, request.FILES or None)
    
    # Проверяем, заполнена ли форма правильно (все поля валидны)
    if form.is_valid():
        # Сохраняем товар в базу данных
        form.save()
        # Перенаправляем на главную страницу (список товаров)
        return redirect('product_list')
    
    # Если форма не валидна или это GET-запрос → показываем форму
    return render(request, 'shop/product_form.html', {'form': form, 'title': 'Добавить товар'})


# ============================================================
# 3. РЕДАКТИРОВАНИЕ ТОВАРА (только для администратора)
# ============================================================

@login_required
def product_update(request, pk):
    """
    Эта функция редактирует существующий товар.
    pk (primary key) = id товара, который приходит из URL (например /edit/5/)
    """
    
    # Проверка на администратора
    if not request.user.is_superuser:
        return redirect('product_list')
    
    # Находим товар в базе данных по его id (pk)
    # Если товара с таким id нет → ошибка 404
    product = get_object_or_404(Product, pk=pk)
    
    # Создаём форму, заполненную данными этого товара
    # instance=product означает "редактируем этот конкретный товар"
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    
    # Если форма заполнена правильно
    if form.is_valid():
        form.save()  # Сохраняем изменения
        return redirect('product_list')
    
    # Показываем форму с текущими данными товара
    return render(request, 'shop/product_form.html', {'form': form, 'title': 'Редактировать товар'})


# ============================================================
# 4. УДАЛЕНИЕ ТОВАРА (только для администратора)
# ============================================================

@login_required
def product_delete(request, pk):
    """
    Эта функция удаляет товар.
    Сначала показывает страницу подтверждения, потом удаляет.
    """
    
    # Проверка на администратора
    if not request.user.is_superuser:
        return redirect('product_list')
    
    # Находим товар
    product = get_object_or_404(Product, pk=pk)
    
    # Если пользователь подтвердил удаление (нажал кнопку "Да")
    if request.method == 'POST':
        product.delete()  # Удаляем товар из базы
        return redirect('product_list')
    
    # Если пользователь просто открыл страницу → показываем подтверждение
    return render(request, 'shop/confirm_delete.html', {'product': product})