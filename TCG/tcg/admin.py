from .models.card import (
    CardSerie, CardUnderSerie, CardType, CardRarity, CardSuperType, CardSubType, CardElementType,
    CardAbility, CardAttack, CardWeakness, CardResistance, CardCondition, CertificationCompany,
    GradingCriteria, CardGrading
)
from .models.market import (CardProduct, DisplayProduct, ShoppingBasket, BasketItem, Order, Payment)
from .models.accounts import User
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, AnonymousUser


class UserAdmin(BaseUserAdmin):
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions', 'user_type')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        if request.user.is_authenticated and request.user.user_type == 'employee':
            return qs.filter(user_type='employee')
        return qs.none()  # Return an empty queryset for unauthorized users

    def has_module_permission(self, request):
        if isinstance(request.user, AnonymousUser) or not request.user.is_authenticated:
            return False  # Anonymous users should not have module permissions
        if request.user.is_superuser:
            return True
        if request.user.user_type == 'employee':
            return request.user.has_perm('myapp.can_access_admin')
        return False

    def has_view_permission(self, request, obj=None):
        if isinstance(request.user, AnonymousUser) or not request.user.is_authenticated:
            return False  # Anonymous users should not have view permissions
        if request.user.is_superuser:
            return True
        if request.user.user_type == 'employee':
            return request.user.has_perm('myapp.can_view_admin')
        return False

# Register the custom UserAdmin
admin.site.register(User, UserAdmin)
admin.site.unregister(Group)

@admin.register(CardSerie)
class CardSerieAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(CardUnderSerie)
class CardUnderSerieAdmin(admin.ModelAdmin):
    list_display = ('name', 'serie', 'code', 'release_date', 'total_cards')
    search_fields = ('name', 'serie__name', 'code')
    list_filter = ('serie',)

@admin.register(CardType)
class CardTypeAdmin(admin.ModelAdmin):
    list_display = ('id_card', 'name', 'rarity', 'get_under_serie_name', 'get_serie_name', 'supertype', 'hp', 'artist')
    search_fields = ('id_card', 'name', 'rarity__rarity', 'underSerie__name', 'underSerie__serie__name', 'supertype__name', 'artist')
    list_filter = ('underSerie', 'rarity', 'supertype', 'hp')

    def get_under_serie_name(self, obj):
        return obj.underSerie.name if obj.underSerie else "N/A"
    get_under_serie_name.short_description = 'Under Serie Name'

    def get_serie_name(self, obj):
        return obj.underSerie.serie.name if obj.underSerie and obj.underSerie.serie else "N/A"
    get_serie_name.short_description = 'Series Name'




@admin.register(CardCondition)
class CardConditionAdmin(admin.ModelAdmin):
    list_display = ('condition',)
    search_fields = ('condition',)

@admin.register(CertificationCompany)
class CertificationCompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'rating')
    search_fields = ('name',)

@admin.register(GradingCriteria)
class GradingCriteriaAdmin(admin.ModelAdmin):
    list_display = ('criteria',)
    search_fields = ('criteria',)

@admin.register(CardGrading)
class CardGradingAdmin(admin.ModelAdmin):
    list_display = ('company', 'get_criteria')
    search_fields = ('company__name',)

    def get_criteria(self, obj):
        return ", ".join([criteria.criteria for criteria in obj.grading_criteria.all()])
    get_criteria.short_description = 'Grading Criteria'

@admin.register(CardRarity)
class CardRarityAdmin(admin.ModelAdmin):
    list_display = ('rarity',)
    search_fields = ('rarity',)

@admin.register(CardProduct)
class CardProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'stock_quantity', 'card_type', 'condition', 'grading')
    search_fields = ('name', 'card_type__id_card', 'condition__condition', 'grading__company__name')
    list_filter = ('card_type', 'condition', 'grading')

@admin.register(DisplayProduct)
class DisplayProductAdmin(admin.ModelAdmin):
    list_display = ('display_type', 'name', 'price')
    search_fields = ('name', 'display_type')

@admin.register(ShoppingBasket)
class ShoppingBasketAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'updated_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at', 'updated_at')

@admin.register(BasketItem)
class BasketItemAdmin(admin.ModelAdmin):
    list_display = ('basket', 'product', 'display_product', 'quantity', 'get_total_price')
    search_fields = ('basket__user__username', 'product__name', 'display_product__name')
    readonly_fields = ('get_total_price',)

    def get_total_price(self, obj):
        return obj.get_total_price()
    get_total_price.short_description = 'Total Price'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('user', 'basket', 'total_amount', 'created_at', 'updated_at', 'is_paid')
    search_fields = ('user__username', 'basket__id')
    list_filter = ('is_paid',)
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'amount', 'payment_date', 'payment_method')
    search_fields = ('order__id', 'payment_method')
    readonly_fields = ('payment_date',)