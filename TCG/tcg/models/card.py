from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _

class CardSerie(models.Model):
    name = models.CharField(max_length=255, unique=True)  # Nom de la série principale

    def get_cards(self):
        return CardType.objects.filter(serie__underSerie__name=self.name)

    def __str__(self):
        return self.name

class CardUnderSerie(models.Model):
    serie = models.ForeignKey(CardSerie, on_delete=models.CASCADE, null=True, blank=True, related_name="under_series")
    name = models.CharField(max_length=255, unique=True)  # Nom de la sous-série
    code = models.CharField(max_length=50, unique=True, null=True, blank=True)  # Code de la sous-série (ex: 'xy1')
    release_date = models.DateField(null=True, blank=True)  # Date de sortie de la sous-série
    total_cards = models.PositiveIntegerField(null=True, blank=True)  # Nombre total de cartes dans la sous-série
    symbol_image = models.ImageField(upload_to='tcg/templates/static/image/serie', blank=True, null=True)  # URL du symbole de la sous-série
    logo_image = models.ImageField(upload_to='tcg/templates/static/image/serie', blank=True, null=True)  # URL du logo de la sous-série

    def __str__(self):
        return f"{self.serie.name if self.serie else ''} - {self.name}"

    def get_cards(self):
        return CardType.objects.filter(underSerie=self)

class CardRarity(models.Model):
    rarity = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.rarity

class CardSuperType(models.Model):
    name = models.CharField(max_length=50, unique=True)  # Ensure the supertype is unique

    def __str__(self):
        return self.name

class CardSubType(models.Model):
    name = models.CharField(max_length=100, unique=True)  # Ensure the subtype is unique

    def __str__(self):
        return self.name

class CardElementType(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class CardAbility(models.Model):
    name = models.CharField(max_length=255)
    text = models.TextField()
    ability_type = models.CharField(max_length=50)  # Ability or Pokémon-Power

    def __str__(self):
        return self.name

class CardAttack(models.Model):
    name = models.CharField(max_length=255)
    text = models.TextField(blank=True, null=True)
    damage = models.CharField(max_length=10, blank=True, null=True)
    cost = models.CharField(max_length=255, blank=True, null=True)  # List of energy types as comma-separated values
    converted_energy_cost = models.PositiveIntegerField()

    def __str__(self):
        return self.name

class CardWeakness(models.Model):
    element_type = models.ForeignKey(CardElementType, on_delete=models.CASCADE)
    value = models.CharField(max_length=10)

    def __str__(self):
        return f"Weak to {self.element_type.name} by {self.value}"

class CardResistance(models.Model):
    element_type = models.ForeignKey(CardElementType, on_delete=models.CASCADE)
    value = models.CharField(max_length=10)

    def __str__(self):
        return f"Resistant to {self.element_type.name} by {self.value}"

class CardType(models.Model):
    id_card = models.CharField(max_length=255, unique=True)  # ID unique de la carte (ex: 'xy1-1')
    name = models.CharField(max_length=255)  # Nom de la carte (ex: 'Venusaur-EX')
    supertype = models.ForeignKey(CardSuperType, on_delete=models.CASCADE, null=True, blank=True)  # Supertype (ex: 'Pokémon')
    subtypes = models.ManyToManyField(CardSubType, blank=True)  # Subtypes as Many-to-Many relationship
    hp = models.CharField(max_length=10, null=True, blank=True)  # Points de vie (ex: 180)
    types = models.ManyToManyField(CardElementType, blank=True)  # Types as Many-to-Many relationship
    evolves_from = models.CharField(max_length=255, null=True, blank=True)  # Évolution précédente
    evolves_to = models.CharField(max_length=255, null=True, blank=True)  # Évolution suivante
    rarity = models.ForeignKey(CardRarity, on_delete=models.CASCADE, null=True, blank=True)  # Rareté de la carte
    artist = models.CharField(max_length=255, null=True, blank=True)  # Artiste
    flavor_text = models.TextField(null=True, blank=True)  # Flavor text of the card
    retreat_cost = models.ManyToManyField(CardElementType, blank=True, related_name='retreat_cost')  # Energy types for retreat cost
    converted_retreat_cost = models.PositiveIntegerField(null=True, blank=True)  # Calculated from retreat cost
    rules = models.TextField(null=True, blank=True)  # Special rules of the card
    abilities = models.ManyToManyField(CardAbility, blank=True)  # Abilities of the card
    attacks = models.ManyToManyField(CardAttack, blank=True)  # Attacks of the card
    weaknesses = models.ManyToManyField(CardWeakness, blank=True)  # Weaknesses of the card
    resistances = models.ManyToManyField(CardResistance, blank=True)  # Resistances of the card
    national_pokedex_numbers = models.CharField(max_length=100, null=True, blank=True)  # Numéros du Pokédex
    image_small = models.ImageField(upload_to='tcg/templates/static/image/products/small', blank=True, null=True)  # URL de la petite image
    image_large = models.ImageField(upload_to='tcg/templates/static/image/products/large', blank=True, null=True)
    underSerie = models.ForeignKey(CardUnderSerie, on_delete=models.CASCADE, null=True, blank=True)  # Correct field added

    def __str__(self):
        return self.name


class Pricing(models.Model):
    card = models.ForeignKey(CardType, on_delete=models.CASCADE)
    low = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    mid = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    high = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    market = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    direct_low = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    updated_at = models.DateField()

    def __str__(self):
        return f"Pricing for {self.card.name} (updated at {self.updated_at})"


class CardCondition(models.Model):
    CONDITION_CHOICES = [
        ('Mint', 'Mint'),
        ('Near Mint', 'Near Mint'),
        ('Excellent', 'Excellent'),
        ('Good', 'Good'),
        ('Fair', 'Fair'),
        ('Poor', 'Poor'),
    ]
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES)

    def __str__(self):
        return self.condition


class CertificationCompany(models.Model):
    COMPANY_CHOICES = [
        ('PSA', 'PSA'),
        ('PCA', 'PCA'),
        ('CCC', 'CCC'),
        ('Other', 'Autre'),
    ]
    name = models.CharField(max_length=50, choices=COMPANY_CHOICES)
    rating = models.DecimalField(max_digits=3, decimal_places=1)

    def __str__(self):
        return self.name


class GradingCriteria(models.Model):
    CRITERIA_CHOICES = [
        ('Corners', 'Coins'),
        ('Centering', 'Centrage'),
        ('Edges', 'Bords'),
        ('Surface', 'Surface'),
    ]
    criteria = models.CharField(max_length=20, choices=CRITERIA_CHOICES)
    rating = models.DecimalField(max_digits=3, decimal_places=1)

    def __str__(self):
        return self.criteria


class CardGrading(models.Model):
    company = models.ForeignKey(CertificationCompany, on_delete=models.PROTECT)
    grading_criteria = models.ManyToManyField(GradingCriteria, related_name='CardGrading')

    def __str__(self):
        return f"Grading by {self.company.name}"




class ScraperProgress(models.Model):
    task_name = models.CharField(max_length=255, unique=True)
    current_page = models.PositiveIntegerField(default=1)
    total_cards_imported = models.PositiveIntegerField(default=0)