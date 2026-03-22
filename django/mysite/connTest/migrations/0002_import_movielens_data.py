"""Data migration to import MovieLens 1M movie metadata."""
import os
import re
from django.db import migrations


def import_movielens_data(apps, schema_editor):
    """Import movies from MovieLens 1M dataset.

    Parses movies.dat format: MovieID::Title (Year)::Genres
    Example: 1::Toy Story (1995)::Animation|Children's|Comedy

    Creates Genre and Movie records with many-to-many relationships.
    """
    Movie = apps.get_model('connTest', 'Movie')
    Genre = apps.get_model('connTest', 'Genre')

    # Path to movies.dat (relative to project root)
    data_path = os.path.join(
        os.path.dirname(__file__), '..', '..', '..', '..',
        'learning', 'ml-1m', 'movies.dat'
    )

    if not os.path.exists(data_path):
        # Try alternative path (from project root direct)
        data_path = os.path.join(
            os.path.dirname(__file__), '..', '..', '..', '..', '..',
            'learning', 'ml-1m', 'movies.dat'
        )

    if not os.path.exists(data_path):
        print(f"Warning: movies.dat not found at {data_path}")
        return

    print(f"Importing MovieLens data from {data_path}")

    movies_created = 0
    genres_created = 0
    relationships_created = 0

    # Pattern to extract year from title: "Movie Title (1995)"
    year_pattern = re.compile(r'\((\d{4})\)$')

    with open(data_path, 'r', encoding='latin-1') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            # Parse: MovieID::Title (Year)::Genres
            parts = line.split('::')
            if len(parts) != 3:
                continue

            movie_id = int(parts[0])
            title_year = parts[1]
            genres_str = parts[2]

            # Extract year from title
            year_match = year_pattern.search(title_year)
            if year_match:
                year = int(year_match.group(1))
                # Remove year from title
                title = year_pattern.sub('', title_year).strip()
            else:
                year = None
                title = title_year.strip()

            # Create movie
            movie, created = Movie.objects.get_or_create(
                movie_id=movie_id,
                defaults={
                    'title': title,
                    'year': year
                }
            )
            if created:
                movies_created += 1

            # Create genres and add to movie
            for genre_name in genres_str.split('|'):
                genre_name = genre_name.strip()
                if not genre_name:
                    continue

                # Normalize genre name
                genre_name = genre_name.replace("'s", "s")  # Children's -> Childrens

                genre, created = Genre.objects.get_or_create(
                    name__iexact=genre_name,
                    defaults={'name': genre_name}
                )
                if created:
                    genres_created += 1

                # Add genre to movie if not already added
                if not movie.genres.filter(pk=genre.pk).exists():
                    movie.genres.add(genre)
                    relationships_created += 1

    print(f"Import complete: {movies_created} movies, {genres_created} genres, "
          f"{relationships_created} relationships created")


def reverse_import(apps, schema_editor):
    """Reverse migration - clear all imported data."""
    Movie = apps.get_model('connTest', 'Movie')
    Genre = apps.get_model('connTest', 'Genre')

    # Clear many-to-many relationships first
    for movie in Movie.objects.all():
        movie.genres.clear()

    # Delete all movies and genres
    Movie.objects.all().delete()
    Genre.objects.all().delete()

    print("MovieLens data cleared")


class Migration(migrations.Migration):
    dependencies = [
        ('connTest', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(import_movielens_data, reverse_import),
    ]
