import os
import time
import requests
from celery import shared_task
from django.core.files import File
from io import BytesIO
from pokemontcgsdk import Card
from pokemontcgsdk import RestClient
from .models.card import CardType, CardSuperType, CardSubType, CardRarity, CardElementType, CardSerie, CardUnderSerie, ScraperProgress
from datetime import datetime

# Ensure this path matches your project's structure
IMAGE_DIR = 'tcg/templates/static/image/products/'
api_key='' # todo : need conf .env
RestClient.configure(api_key)

import logging
logger = logging.getLogger(__name__)

def save_image_from_url(url, filename):
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    # Download image
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an error for bad status codes
        image_content = BytesIO(response.content)
        with open(filename, 'wb') as file:
            file.write(image_content.getvalue())
        return filename
    except requests.exceptions.RequestException as e:
        logger.error(f"Error downloading image from {url}: {e}")
        return None


MAX_CARDS = 10000

@shared_task
def import_pokemon_cards():
    # Get progress or start from the beginning
    progress, created = ScraperProgress.objects.get_or_create(
        task_name='import_pokemon_cards', defaults={'current_page': 1, 'total_cards_imported': 0})

    page = progress.current_page
    page_size = 250
    total_cards_imported = progress.total_cards_imported
    cards_to_create = []

    while total_cards_imported < MAX_CARDS:
        cards = Card.where(page=page, pageSize=page_size)
        if not cards:
            break  # No more cards to scrape

        for card in cards:
            # Fetch or create supertype
            supertype, _ = CardSuperType.objects.get_or_create(name=card.supertype)

            # Fetch or create subtypes
            subtypes = []
            if card.subtypes:
                for subtype_name in card.subtypes:
                    subtype, _ = CardSubType.objects.get_or_create(name=subtype_name)
                    subtypes.append(subtype)

            # Fetch or create rarity
            rarity = None
            if card.rarity:
                rarity, _ = CardRarity.objects.get_or_create(rarity=card.rarity)

            # Fetch or create types
            types = []
            if card.types:
                for element_type_name in card.types:
                    element_type, _ = CardElementType.objects.get_or_create(name=element_type_name)
                    types.append(element_type)

            # Fetch or create series (CardSerie)
            serie, _ = CardSerie.objects.get_or_create(name=card.set.series)

            # Reformat releaseDate to the correct format (YYYY-MM-DD)
            release_date_str = card.set.releaseDate
            try:
                release_date = datetime.strptime(release_date_str, '%Y/%m/%d').strftime('%Y-%m-%d')
            except ValueError:
                release_date = None  # Handle cases where the date is invalid or missing

            # Now use this formatted release_date when saving to the database
            under_serie, _ = CardUnderSerie.objects.get_or_create(
                name=card.set.name,
                serie=serie,
                defaults={
                    'code': card.set.id,
                    'release_date': release_date,  # Pass the correctly formatted date
                    'total_cards': card.set.total,
                    'symbol_image': card.set.images.symbol,
                    'logo_image': card.set.images.logo,
                }
            )


            # Define paths for images
            small_image_path = os.path.join(IMAGE_DIR, 'small', f"{card.id}_small.png")
            large_image_path = os.path.join(IMAGE_DIR, 'large', f"{card.id}_large.png")

            # Download and save images
            save_image_from_url(card.images.small, small_image_path)
            save_image_from_url(card.images.large, large_image_path)

            # Create card instance
            new_card = CardType(
                id_card=card.id,
                name=card.name,
                supertype=supertype,
                hp=card.hp,
                evolves_from=card.evolvesFrom,
                rarity=rarity,
                artist=card.artist,
                flavor_text=card.flavorText,
                national_pokedex_numbers=', '.join(
                    map(str, card.nationalPokedexNumbers)) if card.nationalPokedexNumbers else None,
                image_small=os.path.relpath(small_image_path, start='tcg/templates/static'),
                image_large=os.path.relpath(large_image_path, start='tcg/templates/static'),
                underSerie=under_serie  # Associate with underSerie
            )
            new_card.save()

            new_card.subtypes.set(subtypes)
            new_card.types.set(types)

            cards_to_create.append(new_card)
            total_cards_imported += 1

            # Stop if we reach the limit
            if total_cards_imported >= MAX_CARDS:
                break

        # Bulk create in batches
        if len(cards_to_create) >= 1000:
            CardType.objects.bulk_create(cards_to_create, ignore_conflicts=True)
            cards_to_create = []

        page += 1
        time.sleep(1)  # Avoid hitting API limits

        # Save progress after each page
        progress.current_page = page
        progress.total_cards_imported = total_cards_imported
        progress.save()

    # Insert remaining cards
    if cards_to_create:
        CardType.objects.bulk_create(cards_to_create, ignore_conflicts=True)

    # Save final progress
    progress.current_page = page
    progress.total_cards_imported = total_cards_imported
    progress.save()