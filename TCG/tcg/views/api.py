

# Local application imports
from tcg.models.market import CardProduct, CardType, BasketItem, ShoppingBasket
from tcg.models.card import CardSerie
from tcg.tasks import import_pokemon_cards
from ninja import NinjaAPI, Schema
from typing import List

from django.core.paginator import Paginator
from django.core.cache import cache

from ninja import Schema
from ninja_jwt.schema import TokenObtainPairInputSchema
from ninja_jwt.tokens import RefreshToken
from ninja_extra import api_controller, route, NinjaExtraAPI
from ninja_jwt.controller import TokenObtainPairController, NinjaJWTDefaultController
from tcg.schemas import CardTypeSchema, RegisterSchema, PaginatedResponse, CardSetSchema, CardUnderSerie

from django.middleware.csrf import get_token
from django.contrib.auth import get_user_model
from ninja import Router
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django.http import JsonResponse

router = Router()
api = NinjaExtraAPI(csrf=False)
api.register_controllers(NinjaJWTDefaultController)
api.add_router("/", router)



@api.post("/register")
def register(request, data: RegisterSchema):
    User = get_user_model()
    try:
        validate_password(data.password)

        user = User.objects.create_user(
            username=data.username,
            email=data.email,
            password=data.password,
            user_type="customer"
        )
        return {"success": True, "user": user.username}
    except ValidationError as e:
        return {"success": False, "errors": str(e)}
    except Exception as e:
        return {"success": False, "errors": str(e)}


@api.post("/logout")
def logout(request):
    try:
        # Extract the refresh token from the request (e.g., from headers or body)
        refresh_token = request.data.get("refresh_token")

        if not refresh_token:
            return JsonResponse({"error": "Refresh token is required."}, status=400)

        # Create a RefreshToken instance and blacklist it
        token = RefreshToken(refresh_token)
        token.blacklist()

        return JsonResponse({"message": "Logout successful, token blacklisted."}, status=200)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)  




@api.get("/allCard", response=PaginatedResponse)
def all_card_types_list_view(request, page: int = 1, per_page: int = 10):
    """
    API endpoint to fetch all card types with pagination and caching.
    """
    cache_key = f"card_types_page_{page}_per_page_{per_page}"
    cached_data = cache.get(cache_key)

    if cached_data:
        return cached_data

    queryset = CardType.objects.all().select_related(
        'supertype', 'underSerie'
    ).prefetch_related(
        'subtypes', 'types', 'retreat_cost', 'abilities', 'attacks', 'weaknesses', 'resistances'
    ).order_by('name')

    paginator = Paginator(queryset, per_page)
    page_obj = paginator.get_page(page)

    results = []
    for card in page_obj.object_list:
        try:
            result = CardTypeSchema.from_orm(card)
            results.append(result)
        except Exception as e:
            print(f"Error serializing card: {card.id}, Error: {e}")

    data = {
        "results": results,
        "total_count": paginator.count,
        "page": page_obj.number,
        "per_page": per_page
    }

    cache.set(cache_key, data, timeout=60 * 15)  # Cache for 15 minutes
    return data


@api.post("/proccessData")
def trigger_import(request):
    # Call the Celery task
    import_pokemon_cards.delay()
    return {"message": "Task triggered successfully."}


@api.get("/getSet", response=List[CardSetSchema])
def get_set(request):
    """
    API endpoint to fetch all sets (series and under series) with caching.
    """
    cache_key = "card_sets"
    cached_data = cache.get(cache_key)

    if cached_data:
        return cached_data

    # Fetch all series and their under series from the database
    series_queryset = CardSerie.objects.all().prefetch_related('under_series')

    # Structure the data
    results = []
    for serie in series_queryset:
        under_series = serie.under_series.all()
        under_series_data = []
        for under_serie in under_series:
            under_serie_data = {
                "name": under_serie.name,
                "code": under_serie.code,
                "release_date": under_serie.release_date,
                "total_cards": under_serie.total_cards,
                "symbol_image": under_serie.symbol_image.url if under_serie.symbol_image else None,
                "logo_image": under_serie.logo_image.url if under_serie.logo_image else None,
            }
            under_series_data.append(under_serie_data)

        serie_data = {
            "name": serie.name,
            "under_series": under_series_data
        }

        results.append(serie_data)

    # Cache the results for 15 minutes
    cache.set(cache_key, results, timeout=60 * 15)

    return results

