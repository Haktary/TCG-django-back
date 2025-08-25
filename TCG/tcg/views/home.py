# Standard library imports
from functools import wraps
from collections import defaultdict
from os import wait3

# Django imports
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView
from django.views import View
from django.views.generic import ListView, DetailView



# Local application imports
from tcg.forms import UserRegistrationForm, CustomAuthenticationForm
from tcg.models.accounts import User
from tcg.models.market import CardProduct, CardType, BasketItem, ShoppingBasket
from tcg.models.card import CardSerie


def inject_card_series(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Fetch all card series and their under-series
        card_series = CardSerie.objects.all().prefetch_related('under_series')

        # Organize card series into a dictionary
        menu_dict = {}
        for serie in card_series:
            under_series = serie.under_series.all()  # Access related under-series using 'related_name'
            menu_dict[serie.name] = [under_serie.name for under_serie in under_series]  # Use 'name' instead of 'underSerie'

        # Prepare the context with card series
        context = kwargs.get('context', {})
        context.update({'card_series': menu_dict})

        # Call the view function with updated context
        return view_func(request, context=context, *args, **kwargs)

    return wrapper



def superadmin_only(user):
    return user.is_superuser

def employee_only(user):
    if (user.is_superuser or user.is_authenticated and user.user_type == 'employee') :
        return user.is_authenticated

def customer_only(user):
    return user.is_authenticated and user.user_type == 'customer'

@user_passes_test(superadmin_only)
def hello_superadmin(request):
    return HttpResponse("Hello, Superadmin")

@user_passes_test(employee_only)
def hello_employee(request):
    return HttpResponse("Hello, Employee")

@user_passes_test(customer_only)
def hello_customer(request):
    return HttpResponse("Hello, Customer")

@inject_card_series
def home(request, context=None):
    # Assuming you have some additional data to pass to the context (if needed)
    if context is None:
        context = {}

    # Add other context data if necessary
    context['other_data'] = 'Some other data'

    return render(request, 'shop/home/home.html', context)
def products(request):
    return render(request, 'shop/card/card_products.html')

@inject_card_series
def register(request, context=None):
    if request.method == 'POST':
        register_form = UserRegistrationForm(request.POST)
        if register_form.is_valid():
            register_form.save()
            username = register_form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}!')
            return redirect('login')
    else:
        register_form = UserRegistrationForm()

    login_form = CustomAuthenticationForm()
    context['login_form'] = login_form
    context['register_form'] = register_form
    return render(request, 'shop/accounts/accounts.html', context)

@inject_card_series
def login_view(request, context=None):
    if request.method == 'POST':
        login_form = CustomAuthenticationForm(request, data=request.POST)
        if login_form.is_valid():
            username = login_form.cleaned_data.get('username')
            password = login_form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.info(request, f'You are now logged in as {username}.')
                return redirect('home')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        login_form = CustomAuthenticationForm()

    context['login_form'] = login_form
    context['register_form'] = UserRegistrationForm()
    return render(request, 'shop/accounts/accounts.html', context)




class AllCardTypesListView(ListView):
    model = CardType
    template_name = 'shop/card/card_products_list.html'
    context_object_name = 'card_types'
    paginate_by = 10

    def get_queryset(self):
        # Fetch all card types without filtering
        queryset = CardType.objects.all()
        # Order by name to maintain consistency
        queryset = queryset.order_by('name')
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['serie_name'] = 'Toutes les Séries'
        context['under_serie'] = 'Toutes les Sous-Séries'
        return context


class CardTypeListView(ListView):
    model = CardType
    template_name = 'shop/card/card_products_list.html'
    context_object_name = 'card_types'
    paginate_by = 10

    def get_queryset(self):
        queryset = CardType.objects.all()
        serie_name = self.kwargs.get('serie_name')
        under_serie_name = self.kwargs.get('under_serie')

        if serie_name:
            queryset = queryset.filter(underSerie__serie__name=serie_name)

        if under_serie_name:
            queryset = queryset.filter(underSerie__name=under_serie_name)

        # Order by name to avoid warnings
        queryset = queryset.order_by('name')
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['serie_name'] = self.kwargs.get('serie_name', 'Toutes les Séries')
        context['under_serie'] = self.kwargs.get('under_serie', 'Toutes les Sous-Séries')
        return context


class CardProductListView(DetailView):
    model = CardType
    template_name = 'shop/card/card_product_detail.html'
    context_object_name = 'card_type'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        card_type = self.get_object()
        context['card_products'] = CardProduct.objects.filter(card_type=card_type)
        print(CardProduct.price)
        return context



def add_to_cart(request, product_id):
    product = get_object_or_404(CardProduct, id=product_id)
    basket, created = ShoppingBasket.objects.get_or_create(user=request.user)
    item, created = BasketItem.objects.get_or_create(basket=basket, product=product)
    if not created:
        item.quantity += 1
        item.save()
    return redirect('card_product_list', pk=product.card_type.id)









