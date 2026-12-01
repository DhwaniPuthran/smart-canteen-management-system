from django.urls import path
from . import views

from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', views.index,name='index'),
    path('Menu/', views.Menu),
    path('pre_order/', views.pre_order, name='pre_order'),
    path('add_student/', views.add_student, name='add_student'),
    path('your_order/', views.your_order, name='your_order'),
    path('delete_order/<int:id>/', views.delete_order, name='delete_order'),
    path('update_order/<int:id>/', views.update_order, name='update_order'),
    path('contact/', views.contact, name='contact'),
    path('upload/', views.upload_document, name='upload'),
    path('user_menu/', views.user_menu, name='user_menu'),



    path("signup/", views.signup, name="signup"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("password-reset/", auth_views.PasswordResetView.as_view(
        template_name = "djangoapp/password_reset.html"
    ), name = "password_reset"),

    path("password-reset/done/", auth_views.PasswordResetDoneView.as_view(
        template_name = "djangoapp/password_reset_done.html"
    ), name = "password_reset_done"),

    path("reset/<uidb64>/<token>/",auth_views.PasswordResetConfirmView.as_view
        (template_name = "djangoapp/password_reset_confirm.html"), name= "password_reset_confirm"),

    path("reset/done/",auth_views.PasswordResetCompleteView.as_view
        (template_name = "djangoapp/password_reset_complete.html"), name= "password_reset_complete"),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('user-dashboard/', views.user_dashboard, name='user_dashboard'),
    path('manage-profile/', views.manage_profile, name='manage_profile'),

    # 29-11-2026
    path('admin-categories/', views.manage_categories, name='manage_categories'),

    path('edit-category/<int:id>/', views.edit_category, name='edit_category'),

    path('delete-category/<int:id>/', views.delete_category, name='delete_category'),
    path('admin-food-items/', views.manage_food_items, name='manage_food_items'),
    path('edit-food-item/<int:id>/', views.edit_food_item, name='edit_food_item'),
    path('delete-food-item/<int:id>/', views.delete_food_item, name='delete_food_item'),

    path('admin-orders/', views.manage_orders, name='manage_orders'),
    path('update-order-status/<int:id>/', views.update_order_status, name='update_order_status'),

    path('feedback/<int:id>/', views.submit_feedback, name='submit_feedback'),

    path('admin-feedback/', views.manage_feedback, name='manage_feedback'),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)