from django.shortcuts import render, redirect, get_object_or_404
# from .models import FoodOrder, Student
from .models import (
    FoodOrder,
    Student,
    FoodCategory,
    FoodItem,
    OrderItem,
    Feedback
)
from .forms import (
    SignupForm,
    DocumentForm,
    FoodCategoryForm,
    FoodItemForm,
    FeedbackForm
)
from django.db import transaction
from django.db.models import Sum, F, DecimalField
from decimal import Decimal
from .forms import SignupForm
from django.contrib.auth import login,logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from functools import wraps
from django.contrib.auth.models import Group
from .forms import DocumentForm # Form Used to Accept File
from .models import Document # Model used to store info in DB
from django.contrib import messages
from .forms import FoodCategoryForm 
from .models import FoodItem, OrderItem
from .forms import FoodItemForm


# Create your views here.
from django.http import HttpResponse

def Menu(request):
    food_items = FoodItem.objects.all()

    return render(request, 'djangoapp/Menu.html', {
        'food_items': food_items
    })

@login_required
def pre_order(request):
    student = get_object_or_404(
        Student,
        user=request.user
    )

    food_items = FoodItem.objects.filter(
        is_available=True
    ).select_related('category').order_by(
        'category__name', 'name'
    )

    return render(request, 'djangoapp/pre_order.html', {
        'username': request.user.username,
        'student_id': student.student_id,
        'food_items': food_items
    })

def signup(request):
    if request.method == "POST":
        form = SignupForm(request.POST)

        if form.is_valid():
            user = form.save()

            Student.objects.create(
                user=user,
                student_id=form.cleaned_data['student_id']
            )

            user_group, created = Group.objects.get_or_create(name="User")
            user.groups.add(user_group)

            login(request, user)
            # form.cleaned_data['student_id'] retrieves the validated student ID from the signup form.
            request.session['student_id'] = form.cleaned_data['student_id']
            return redirect('user_dashboard')

    else:
        form = SignupForm()

    return render(request, 'djangoapp/signup.html', {'form': form})


# def user_login(request):
#     if request.method == "POST":
#         form = AuthenticationForm(request,data = request.POST)
#         if form.is_valid():
#             login(request,form.get_user())
#             return redirect('index')
#     else:
#         form = AuthenticationForm()
#     return render(request,'djangoapp/login.html',{'form':form})


def user_login(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()

            print("Username:", user.username)
            print("Superuser:", user.is_superuser)
            print("Groups:", list(user.groups.values_list("name", flat=True)))

            if user.is_superuser or user.groups.filter(name="Admin").exists():
                login(request, user)
                return redirect("admin_dashboard")

            elif user.groups.filter(name="User").exists():
                login(request, user)




                # Gets stud data from the tbl
                student = Student.objects.get(user=user)
                # Assigns the id in session
                request.session['student_id'] = student.student_id
                return redirect("user_dashboard")

            else:
                print("No Admin or User group assigned!")
        else:
            print("LOGIN ERRORS:", form.errors)

    else:
        form = AuthenticationForm()

    return render(request, "djangoapp/login.html", {"form": form})


@login_required
def index(request):

    if request.user.is_superuser or request.user.groups.filter(name="Admin").exists():
        return redirect('admin_dashboard')

    elif request.user.groups.filter(name="User").exists():
        return redirect('user_dashboard')

    return redirect('login')

@login_required
def user_logout(request):
    if request.method == "POST":
        # Inbuilt function to clear the session - cookies
        logout(request)
        return redirect("login")
    return redirect('login')




@login_required
def add_student(request):

    if request.method != "POST":
        return redirect('pre_order')

    student = get_object_or_404(Student, user=request.user)

    food_ids = request.POST.getlist('food[]')
    quantities = request.POST.getlist('quantity[]')

    pickup_time = request.POST.get('pickup')
    instructions = request.POST.get('instructions', '')

    # Read add-ons
    cheese = request.POST.get('cheese') == 'cheese'
    sauce = request.POST.get('sauce') == 'sauce'
    fries = request.POST.get('fries') == 'fries'

    # Validate selected food items
    if not food_ids or len(food_ids) != len(quantities):
        messages.error(request, "Please select at least one food item.")
        return redirect('pre_order')

    if not pickup_time:
        messages.error(request, "Please select a pickup time.")
        return redirect('pre_order')

    order_items = []

    for food_id, quantity in zip(food_ids, quantities):

        try:
            food_id = int(food_id)
            quantity = int(quantity)

            if quantity < 1:
                raise ValueError

        except (ValueError, TypeError):
            messages.error(request, "Please enter valid food items and quantities.")
            return redirect('pre_order')

        food_item = FoodItem.objects.filter(
            id=food_id,
            is_available=True
        ).first()

        if food_item is None:
            messages.error(request, "One of the selected food items is unavailable.")
            return redirect('pre_order')

        order_items.append((food_item, quantity))

    # Create one order and save add-ons only once
    with transaction.atomic():

        order = FoodOrder.objects.create(
            student=student,
            pickup_time=pickup_time,
            instructions=instructions,
            cheese=cheese,
            sauce=sauce,
            fries=fries
        )

        # Create multiple food items without adding add-on charges
        for food_item, quantity in order_items:

            OrderItem.objects.create(
                order=order,
                food_item=food_item,
                quantity=quantity,
                unit_price=food_item.price,
                cheese=False,
                sauce=False,
                fries=False
            )

    messages.success(request, "Your order has been placed successfully!")

    return redirect('your_order')
@login_required
def your_order(request):

    student = get_object_or_404(Student, user=request.user)

    orders = FoodOrder.objects.filter(
        student=student
    ).prefetch_related(
        'items__food_item'
    ).order_by('-order_date')

    for order in orders:

        # Calculate food total
        food_total = sum(
            (item.subtotal for item in order.items.all()),
            Decimal('0.00')
        )

        # Calculate add-on charges ONCE per order
        addon_total = Decimal('0.00')

        if order.cheese:
            addon_total += Decimal('15.00')

        if order.sauce:
            addon_total += Decimal('10.00')

        if order.fries:
            addon_total += Decimal('100.00')

        order.addon_total = addon_total
        order.total_amount = food_total + addon_total

        # Prepare add-on display
        addons = []

        if order.cheese:
            addons.append("Extra Cheese")

        if order.sauce:
            addons.append("Extra Sauce")

        if order.fries:
            addons.append("French Fries")

        order.addons_display = ", ".join(addons) if addons else "None"

    return render(
        request,
        "djangoapp/your_order.html",
        {"orders": orders}
    )


from django.shortcuts import get_object_or_404
@login_required
def delete_order(request, id):

    student = get_object_or_404(
        Student,
        user=request.user
    )

    order = get_object_or_404(
        FoodOrder,
        id=id,
        student=student
    )

    if request.method == 'POST':

        order.delete()

        messages.success(
            request,
            f"Order #{id} deleted successfully!"
        )

    return redirect('your_order')



# Role checking decorator
def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            if request.user.groups.filter(name=role).exists():
                return view_func(request, *args, **kwargs)

            return render(
                request,
                "djangoapp/access_denied.html",
                status=403
            )

        return wrapper
    return decorator


# Admin Dashboard
# @role_required('Admin')
# def admin_dashboard(request):
#     return render(request, "djangoapp/admin_dashboard.html")

@role_required('Admin')
def admin_dashboard(request):

    total_food_items = FoodItem.objects.count()

    total_categories = FoodCategory.objects.count()

    total_orders = FoodOrder.objects.count()

    total_students = Student.objects.count()

    total_feedback = Feedback.objects.count()

    total_revenue = OrderItem.objects.filter(
        order__status="Completed"
    ).aggregate(
        total=Sum(
            F('unit_price') * F('quantity'),
            output_field=DecimalField(max_digits=12, decimal_places=2)
        )
    )['total'] or Decimal('0.00')

    recent_orders = FoodOrder.objects.select_related(
        'student'
    ).prefetch_related(
        'items__food_item'
    ).order_by('-order_date')[:5]

    context = {
        'total_food_items': total_food_items,
        'total_categories': total_categories,
        'total_orders': total_orders,
        'total_students': total_students,
        'total_feedback': total_feedback,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
    }

    return render(
        request,
        'djangoapp/admin_dashboard.html',
        context
    )

# 29-11-2026

@role_required('Admin')
def manage_categories(request):

    categories = FoodCategory.objects.all().order_by('id')

    if request.method == 'POST':
        form = FoodCategoryForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Category added successfully!")
            return redirect('manage_categories')

    else:
        form = FoodCategoryForm()

    return render(request, 'djangoapp/manage_categories.html', {
        'form': form,
        'categories': categories
    })


@role_required('Admin')
def edit_category(request, id):

    category = get_object_or_404(FoodCategory, id=id)

    if request.method == 'POST':
        form = FoodCategoryForm(request.POST, instance=category)

        if form.is_valid():
            form.save()
            messages.success(request, "Category updated successfully!")
            return redirect('manage_categories')

    else:
        form = FoodCategoryForm(instance=category)

    return render(request, 'djangoapp/edit_category.html', {
        'form': form,
        'category': category
    })


@role_required('Admin')
def delete_category(request, id):

    category = get_object_or_404(FoodCategory, id=id)

    if request.method == 'POST':

        if category.food_items.exists():
            messages.error(
                request,
                "Cannot delete this category because food items are linked to it."
            )
        else:
            category.delete()
            messages.success(request, "Category deleted successfully!")

        return redirect('manage_categories')

    return redirect('manage_categories')


@role_required('Admin')
def manage_food_items(request):
    food_items = FoodItem.objects.select_related(
        'category'
    ).all().order_by('id')

    if request.method == 'POST':
        form = FoodItemForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Food item added successfully!")
            return redirect('manage_food_items')
    else:
        form = FoodItemForm()

    return render(request, 'djangoapp/manage_food_items.html', {
        'form': form,
        'food_items': food_items
    })


@role_required('Admin')
def edit_food_item(request, id):
    food_item = get_object_or_404(FoodItem, id=id)

    if request.method == 'POST':
        form = FoodItemForm(request.POST, instance=food_item)

        if form.is_valid():
            form.save()
            messages.success(request, "Food item updated successfully!")
            return redirect('manage_food_items')
    else:
        form = FoodItemForm(instance=food_item)

    return render(request, 'djangoapp/edit_food_item.html', {
        'form': form,
        'food_item': food_item
    })


@role_required('Admin')
def delete_food_item(request, id):
    food_item = get_object_or_404(FoodItem, id=id)

    if request.method == 'POST':
        if food_item.orderitem_set.exists():
            food_item.is_available = False
            food_item.save()
            messages.warning(
                request,
                "This food item has order history, so it was marked unavailable instead of deleted."
            )
        else:
            food_item.delete()
            messages.success(request, "Food item deleted successfully!")

    return redirect('manage_food_items')





# User Dashboard
@role_required('User')
def user_dashboard(request):
    return render(request, 'djangoapp/index.html')

# User Profile Image Management
@login_required
def manage_profile(request):

    student = get_object_or_404(
        Student,
        user=request.user
    )

    if request.method == 'POST':

        if 'upload_image' in request.POST:

            if 'profile_image' in request.FILES:

                student.profile_image = request.FILES['profile_image']
                student.save()

                messages.success(
                    request,
                    "Profile image uploaded successfully!"
                )

            else:
                messages.error(
                    request,
                    "Please select an image to upload."
                )

        elif 'remove_image' in request.POST:

            if student.profile_image:
                student.profile_image.delete(save=False)
                student.profile_image = None
                student.save()

                messages.success(
                    request,
                    "Profile image removed successfully!"
                )
        return redirect('manage_profile')

    return render(
        request,
        'djangoapp/manage_profile.html',
        {'student': student}
    )

def contact(request):
    return render(request, 'djangoapp/contact.html')


# Decorator
@role_required('Admin')
def upload_document(request):
    if request.method == 'POST':
        # Create the form , collects normal form data, collects uploaded files
        form = DocumentForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('upload')
    else: # Empty Upload Form is Displayed
        form = DocumentForm()

    # Retrives All Documents in desc order
    documents = Document.objects.all().order_by('-uploaded_at')

    return render(request, 'djangoapp/upload_menu.html', {
        'form': form,
        'documents': documents
    })


# Only Logged- in Users can access this page
@login_required
def user_menu(request):
    # Retrieve Documents
    documents = Document.objects.all().order_by('-uploaded_at')

    # Display Documents
    return render(request, 'djangoapp/user_menu.html', {
        'documents': documents
    })



# Admin order mgt 29-11-2026

@role_required('Admin')
def manage_orders(request):

    orders = FoodOrder.objects.select_related(
        'student'
    ).prefetch_related(
        'items__food_item'
    ).order_by('-order_date')

    selected_status = request.GET.get('status')

    if selected_status:
        orders = orders.filter(status=selected_status)

    for order in orders:
        order.total_amount = sum(
            (item.subtotal for item in order.items.all()),
            Decimal('0.00')
        )

    return render(
        request,
        'djangoapp/manage_orders.html',
        {
            'orders': orders,
            'selected_status': selected_status,
            'status_choices': FoodOrder.STATUS_CHOICES
        }
    )
@login_required
def update_order(request, id):
    student = get_object_or_404(Student, user=request.user)

    order = get_object_or_404(
        FoodOrder,
        id=id,
        student=student
    )

    food_items = FoodItem.objects.filter(
        is_available=True
    ).select_related('category')

    order_items = order.items.select_related(
        'food_item',
        'food_item__category'
    ).all()

    print("ORDER:", order.id)
    print("ORDER ITEMS:", order_items.count())

    if request.method == "POST":
        with transaction.atomic():
            for item in order_items:
                food_id = request.POST.get(f'food_{item.id}')
                quantity = request.POST.get(f'quantity_{item.id}')

                if not food_id or not quantity:
                    messages.error(request, "Please select food and quantity.")
                    return redirect('update_order', id=order.id)

                try:
                    quantity = int(quantity)
                    if quantity < 1:
                        raise ValueError
                except ValueError:
                    messages.error(request, "Quantity must be at least 1.")
                    return redirect('update_order', id=order.id)

                food_item = get_object_or_404(
                    FoodItem,
                    id=food_id,
                    is_available=True
                )

                item.food_item = food_item
                item.quantity = quantity
                item.unit_price = food_item.price
                item.save()

            order.cheese = 'cheese' in request.POST
            order.sauce = 'sauce' in request.POST
            order.fries = 'fries' in request.POST
            order.pickup_time = request.POST.get('pickup')
            order.instructions = request.POST.get('instructions', '')

            order.save()

        messages.success(request, "Order updated successfully!")
        return redirect('your_order')

    return render(request, 'djangoapp/update_order.html', {
        'order': order,
        'order_items': order_items,
        'food_items': food_items,
        'student': student
    })

@role_required('Admin')
def update_order_status(request, id):

    order = get_object_or_404(FoodOrder, id=id)

    if request.method == 'POST':

        new_status = request.POST.get('status')

        valid_statuses = [
            choice[0] for choice in FoodOrder.STATUS_CHOICES
        ]

        if new_status in valid_statuses:

            order.status = new_status
            order.save(update_fields=['status'])

            messages.success(
                request,
                f"Order #{order.id} status updated successfully!"
            )

        else:
            messages.error(request, "Invalid order status.")

    return redirect('manage_orders')



@login_required
def submit_feedback(request, id):

    student = get_object_or_404(
        Student,
        user=request.user
    )

    order = get_object_or_404(
        FoodOrder,
        id=id,
        student=student,
        status='Completed'
    )

    feedback = Feedback.objects.filter(
        order=order
    ).first()

    if request.method == 'POST':

        form = FeedbackForm(
            request.POST,
            instance=feedback
        )

        if form.is_valid():

            feedback_obj = form.save(commit=False)
            feedback_obj.student = student
            feedback_obj.order = order
            feedback_obj.save()

            messages.success(
                request,
                "Thank you! Your feedback has been submitted."
            )

            return redirect('your_order')

    else:
        form = FeedbackForm(instance=feedback)

    return render(
        request,
        'djangoapp/feedback.html',
        {
            'form': form,
            'order': order
        }
    )


@role_required('Admin')
def manage_feedback(request):

    feedbacks = Feedback.objects.select_related(
        'student',
        'order'
    ).order_by('-created_at')

    return render(
        request,
        'djangoapp/manage_feedback.html',
        {
            'feedbacks': feedbacks
        }
    )