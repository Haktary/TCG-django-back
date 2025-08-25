from ninja import Schema, ModelSchema
from typing import List, Optional
from .models.card import CardType, CardSerie, CardUnderSerie, CardRarity, CardSuperType, CardSubType, CardElementType, CardAbility, CardAttack, CardWeakness, CardResistance
from datetime import date

# Simple related field schemas
class CardSerieSchema(ModelSchema):
    class Config:
        model = CardSerie
        model_fields = ['id', 'name']

class CardUnderSerieSchema(ModelSchema):
    serie: Optional[CardSerieSchema]  # Optional relation to the serie
    class Config:
        model = CardUnderSerie
        model_fields = ['id', 'name', 'code', 'release_date', 'total_cards', 'symbol_image', 'logo_image']

class CardRaritySchema(ModelSchema):
    class Config:
        model = CardRarity
        model_fields = ['id', 'rarity']

class CardSuperTypeSchema(ModelSchema):
    class Config:
        model = CardSuperType
        model_fields = ['id', 'name']

class CardSubTypeSchema(ModelSchema):
    class Config:
        model = CardSubType
        model_fields = ['id', 'name']

class CardElementTypeSchema(ModelSchema):
    class Config:
        model = CardElementType
        model_fields = ['id', 'name']

class CardAbilitySchema(ModelSchema):
    class Config:
        model = CardAbility
        model_fields = ['id', 'name', 'text', 'ability_type']

class CardAttackSchema(ModelSchema):
    class Config:
        model = CardAttack
        model_fields = ['id', 'name', 'text', 'damage', 'cost', 'converted_energy_cost']

class CardWeaknessSchema(ModelSchema):
    element_type: CardElementTypeSchema
    class Config:
        model = CardWeakness
        model_fields = ['id', 'element_type', 'value']

class CardResistanceSchema(ModelSchema):
    element_type: CardElementTypeSchema
    class Config:
        model = CardResistance
        model_fields = ['id', 'element_type', 'value']

# Main CardType schema
class CardTypeSchema(ModelSchema):
    supertype: Optional[CardSuperTypeSchema] = None
    subtypes: List[CardSubTypeSchema] = []
    types: List[CardElementTypeSchema] = []
    retreat_cost: List[CardElementTypeSchema] = []
    abilities: List[CardAbilitySchema] = []
    attacks: List[CardAttackSchema] = []
    weaknesses: List[CardWeaknessSchema] = []
    resistances: List[CardResistanceSchema] = []
    underSerie: Optional[CardUnderSerieSchema] = None

    class Config:
        model = CardType
        model_fields = [
            'id', 'id_card', 'name', 'supertype', 'subtypes', 'hp', 'types', 'evolves_from', 'evolves_to',
            'rarity', 'artist', 'flavor_text', 'retreat_cost', 'converted_retreat_cost', 'rules',
            'abilities', 'attacks', 'weaknesses', 'resistances', 'national_pokedex_numbers',
            'image_small', 'image_large', 'underSerie'
        ]





class RegisterSchema(Schema):
    username: str
    email: str
    password: str


class PaginatedResponse(Schema):
    results: List[CardTypeSchema]
    total_count: int
    page: int
    per_page: int



class UnderSerieSchema(ModelSchema):
    name: str
    code: Optional[str] = None
    release_date: Optional[date] = None
    total_cards: Optional[int] = None
    symbol_image: Optional[str] = None
    logo_image: Optional[str] = None

    class Config:
        model = CardUnderSerie
        model_fields = ['name', 'code', 'release_date', 'total_cards', 'symbol_image', 'logo_image']

class CardSetSchema(ModelSchema):
    name: str
    under_series: List[UnderSerieSchema]

    class Config:
        model = CardSerie
        model_fields = ['name']
