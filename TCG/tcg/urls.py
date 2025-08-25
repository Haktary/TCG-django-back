from django.urls import path

import tcg
from django.contrib.auth import views as auth_views
from django.contrib import admin
from tcg.views.home import home, hello_customer, hello_employee, hello_superadmin, register, products, login_view, add_to_cart, CardTypeListView, CardProductListView
from tcg.views.api import api
urlpatterns = [
    path('admin/', admin.site.urls),
    path("", home, name="home"),
    path('hello/superadmin/',hello_superadmin, name='hello_superadmin'),
    path('hello/employee/', hello_employee, name='hello_employee'),
    path('hello/customer/', hello_customer, name='hello_customer'),


    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', register, name='register'),

    path('products/', products, name='products'),
    path('login/', login_view, name='login'),


    path('add-to-cart/<int:product_id>/', add_to_cart, name='add_to_cart'),



    path('cards/', CardTypeListView.as_view(), name='card_products_list'),

    path("api/", api.urls),

    path('cards/<str:serie_name>/', CardTypeListView.as_view(), name='card_products_list_by_serie'),
    path('cards/<str:serie_name>/<str:under_serie>/', CardTypeListView.as_view(), name='card_products_list_by_under_serie'),
    path('card-types/<int:pk>/', CardProductListView.as_view(), name='card_product_detail'),
]

'''
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    path('card-types/', views.CardTypeListView.as_view(), name='card_type_list'),
    path('card-types/<int:pk>/', views.CardProductListView.as_view(), name='card_product_list'),
'''
