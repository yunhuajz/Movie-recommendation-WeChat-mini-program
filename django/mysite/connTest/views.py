"""Django views for movie recommendation API."""
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from . import my_data
import os
from django.conf import settings
import json

# Import recommender and API utilities
from .recommender.registry import get_recommender
from .utils import api_response, api_error, paginated_response

# New API imports
import pandas as pd
from django.db.models import Count, Avg, Q
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from .models import Movie, RecommendationHistory

# Cache for ratings data (loaded once per process)
_ratings_df = None


def _get_ratings_df():
    """Load ratings data for aggregation queries."""
    global _ratings_df
    if _ratings_df is None:
        ratings_path = os.path.join(settings.PROJECT_ROOT, '..', '..', '..', 'learning', 'ml-1m', 'ratings.dat')
        if os.path.exists(ratings_path):
            # ratings.dat format: UserID::MovieID::Rating::Timestamp
            _ratings_df = pd.read_csv(
                ratings_path,
                sep='::',
                engine='python',
                names=['UserID', 'MovieID', 'Rating', 'Timestamp'],
                encoding='latin-1'
            )
        else:
            _ratings_df = pd.DataFrame()
    return _ratings_df


def index(request):
    if(request.method == 'POST'):
        data = request.POST['choice']
        rand_movies_list = my_data.get_random_movies(settings.PROJECT_ROOT)
        results = {}
        for i in range(5):
            result = {}
            result['movie_id'] = rand_movies_list[i][0]
            result['movie_name'] = rand_movies_list[i][1]
            result['movie_genres'] = rand_movies_list[i][2]
            results[str(i)] = result
        results = json.dumps(results)
        return HttpResponse(results)

    elif(request.method == 'GET'):
        return HttpResponse("Hello,this is connTest index.")


@csrf_exempt
def get_rand_movies(request):
    """Get 5 random movies from database."""
    from random import sample
    all_movies = list(Movie.objects.prefetch_related('genres').all())
    if len(all_movies) < 5:
        return api_error("Not enough movies in database", status=500)

    rand_movies = sample(all_movies, 5)
    results = []
    for i, movie in enumerate(rand_movies):
        result = {
            'movie_id': movie.movie_id,
            'movie_name': movie.title,
            'movie_genres': '|'.join([g.name for g in movie.genres.all()])
        }
        results.append(result)

    return api_response(data=results)


@csrf_exempt
def get_this_movie(request):
    """Get a specific movie from database."""
    try:
        movie_id = int(request.POST.get('movie_id'))
    except (ValueError, TypeError):
        return api_error("movie_id is required", status=400)

    try:
        movie = Movie.objects.prefetch_related('genres').get(pk=movie_id)
    except Movie.DoesNotExist:
        return api_error(f"Movie not found: {movie_id}", status=404)

    result = {
        'movie_id': movie.movie_id,
        'movie_name': movie.title,
        'movie_genres': '|'.join([g.name for g in movie.genres.all()])
    }

    return api_response(data={"0": result})


@csrf_exempt
def post_st_movies(request):
    """POST /post_st_movies/

    Same-type movie recommendation using NCF model.
    Returns movies similar to the given movie (content-based).

    Request: POST with movie_id parameter
    Response: JSON with 5 recommended movies
    """
    if request.method != 'POST':
        return api_error("Method not allowed", status=405)

    # Support both POST body and query string
    movie_id_str = request.POST.get('movie_id') or request.GET.get('movie_id')
    print(f"DEBUG post_st_movies: POST={request.POST}, GET={request.GET}, raw body={request.body}")
    if not movie_id_str:
        # Try to parse from request body as JSON
        try:
            import json
            body = json.loads(request.body.decode('utf-8'))
            movie_id_str = body.get('movie_id')
        except (json.JSONDecodeError, AttributeError):
            pass

    try:
        movie_id = int(movie_id_str)
    except (ValueError, TypeError):
        return api_error(f"movie_id must be an integer, got: {movie_id_str}", status=400)

    try:
        recommender = get_recommender()
        recommendations = recommender.recommend_similar_movies(movie_id, top_k=5)
    except Exception as e:
        import traceback
        print(f"Recommendation error: {e}")
        print(traceback.format_exc())
        return api_error(f"Recommendation failed: {str(e)}", status=500)

    if not recommendations:
        return api_error(f"No recommendations found for movie: {movie_id}", status=404)

    # Format response to match legacy format for backward compatibility
    results = {}
    for i, rec in enumerate(recommendations[:5]):
        result = {
            'movie_id': rec['movie_id'],
            'movie_name': rec['title'],
            'movie_genres': '|'.join(rec['genres']) if rec['genres'] else ''
        }
        results[str(i)] = result

    return api_response(data=results)


@csrf_exempt
def post_of_movies(request):
    """POST /post_of_movies/

    User-based movie recommendation using NCF model.
    Returns movies that users who liked this movie would also like.

    Request: POST with movie_id parameter
    Response: JSON with 5 recommended movies
    """
    if request.method != 'POST':
        return api_error("Method not allowed", status=405)

    # Support both POST body and query string
    movie_id_str = request.POST.get('movie_id') or request.GET.get('movie_id')
    if not movie_id_str:
        # Try to parse from request body as JSON
        try:
            import json
            body = json.loads(request.body.decode('utf-8'))
            movie_id_str = body.get('movie_id')
        except (json.JSONDecodeError, AttributeError):
            pass

    try:
        movie_id = int(movie_id_str)
    except (ValueError, TypeError):
        return api_error("movie_id must be an integer", status=400)

    try:
        recommender = get_recommender()
        recommendations = recommender.recommend_for_movie(movie_id, top_k=5)
    except Exception as e:
        import traceback
        print(f"Recommendation error: {e}")
        print(traceback.format_exc())
        return api_error(f"Recommendation failed: {str(e)}", status=500)

    if not recommendations:
        return api_error(f"No recommendations found for movie: {movie_id}", status=404)

    # Format response to match legacy format for backward compatibility
    results = {}
    for i, rec in enumerate(recommendations[:5]):
        result = {
            'movie_id': rec['movie_id'],
            'movie_name': rec['title'],
            'movie_genres': '|'.join(rec['genres']) if rec['genres'] else ''
        }
        results[str(i)] = result

    return api_response(data=results)


# =============================================================================
# New API endpoints for Phase 6
# =============================================================================


@require_http_methods(["GET"])
def movies_by_genre(request, genre):
    """GET /api/movies/genre/<genre>/

    Filter movies by genre name (case-insensitive).
    Supports pagination via ?page=1&limit=20
    """
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 20))

    # Validate pagination params
    if page < 1:
        return api_error("Page must be >= 1", status=400)
    if limit < 1 or limit > 100:
        return api_error("Limit must be between 1 and 100", status=400)

    # Filter movies by genre (case-insensitive)
    movies = Movie.objects.filter(genres__name__iexact=genre)

    if not movies.exists():
        return api_error(f"No movies found for genre: {genre}", status=404)

    paginator = Paginator(movies, limit)

    try:
        page_obj = paginator.page(page)
    except Exception:
        return api_error("Invalid page number", status=400)

    data = [movie.to_dict() for movie in page_obj.object_list]

    return paginated_response(
        data=data,
        page=page,
        limit=limit,
        total=paginator.count
    )


@require_http_methods(["GET"])
def popular_movies(request):
    """GET /api/movies/top/popular/

    Get popular movies ranked by number of ratings received.
    Supports pagination via ?page=1&limit=20
    """
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 20))

    if page < 1:
        return api_error("Page must be >= 1", status=400)
    if limit < 1 or limit > 100:
        return api_error("Limit must be between 1 and 100", status=400)

    ratings_df = _get_ratings_df()

    if ratings_df.empty:
        return api_error("Ratings data not available", status=500)

    # Count ratings per movie and sort descending
    rating_counts = ratings_df.groupby('MovieID').size().reset_index(name='rating_count')
    rating_counts = rating_counts.sort_values('rating_count', ascending=False)

    # Get movie IDs for this page
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    page_movie_ids = rating_counts.iloc[start_idx:end_idx]['MovieID'].tolist()

    # Fetch movies from database
    movies = Movie.objects.filter(movie_id__in=page_movie_ids)
    movie_dict = {m.movie_id: m for m in movies}

    # Build response preserving order and adding rating count
    data = []
    for _, row in rating_counts.iloc[start_idx:end_idx].iterrows():
        movie_id = row['MovieID']
        if movie_id in movie_dict:
            movie_data = movie_dict[movie_id].to_dict()
            movie_data['rating_count'] = int(row['rating_count'])
            data.append(movie_data)

    total = len(rating_counts)

    return paginated_response(
        data=data,
        page=page,
        limit=limit,
        total=total
    )


@require_http_methods(["GET"])
def top_rated_movies(request):
    """GET /api/movies/top/rating/

    Get top-rated movies by average rating (minimum 50 ratings).
    Supports pagination via ?page=1&limit=20
    """
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 20))

    if page < 1:
        return api_error("Page must be >= 1", status=400)
    if limit < 1 or limit > 100:
        return api_error("Limit must be between 1 and 100", status=400)

    ratings_df = _get_ratings_df()

    if ratings_df.empty:
        return api_error("Ratings data not available", status=500)

    # Calculate average rating and count per movie
    movie_stats = ratings_df.groupby('MovieID').agg({
        'Rating': ['mean', 'count']
    }).reset_index()
    movie_stats.columns = ['MovieID', 'avg_rating', 'rating_count']

    # Filter movies with at least 50 ratings
    movie_stats = movie_stats[movie_stats['rating_count'] >= 50]

    # Sort by average rating descending
    movie_stats = movie_stats.sort_values('avg_rating', ascending=False)

    # Get movie IDs for this page
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    page_movie_ids = movie_stats.iloc[start_idx:end_idx]['MovieID'].tolist()

    # Fetch movies from database
    movies = Movie.objects.filter(movie_id__in=page_movie_ids)
    movie_dict = {m.movie_id: m for m in movies}

    # Build response preserving order and adding stats
    data = []
    for _, row in movie_stats.iloc[start_idx:end_idx].iterrows():
        movie_id = row['MovieID']
        if movie_id in movie_dict:
            movie_data = movie_dict[movie_id].to_dict()
            movie_data['avg_rating'] = round(float(row['avg_rating']), 2)
            movie_data['rating_count'] = int(row['rating_count'])
            data.append(movie_data)

    total = len(movie_stats)

    return paginated_response(
        data=data,
        page=page,
        limit=limit,
        total=total
    )


@require_http_methods(["GET"])
def movie_detail(request, movie_id):
    """GET /api/movies/detail/<movie_id>/

    Get detailed information about a specific movie.
    """
    try:
        movie = Movie.objects.get(pk=movie_id)
    except Movie.DoesNotExist:
        return api_error(f"Movie not found: {movie_id}", status=404)

    # Get rating statistics from ratings data
    ratings_df = _get_ratings_df()
    movie_ratings = ratings_df[ratings_df['MovieID'] == movie_id]

    data = movie.to_dict(include_genres=True)

    if not movie_ratings.empty:
        data['rating_stats'] = {
            'avg_rating': round(float(movie_ratings['Rating'].mean()), 2),
            'rating_count': int(len(movie_ratings)),
            'rating_distribution': {
                '1': int((movie_ratings['Rating'] == 1).sum()),
                '2': int((movie_ratings['Rating'] == 2).sum()),
                '3': int((movie_ratings['Rating'] == 3).sum()),
                '4': int((movie_ratings['Rating'] == 4).sum()),
                '5': int((movie_ratings['Rating'] == 5).sum()),
            }
        }
    else:
        data['rating_stats'] = None

    return api_response(data=data)


# =============================================================================
# Recommendation History API endpoints
# =============================================================================


@csrf_exempt
@require_http_methods(["POST"])
def record_recommendation(request):
    """POST /api/recommend/record/

    Record a recommendation in user's history.

    Request body (JSON):
    {
        "user_id": "uuid-string-from-wechat",  // Required
        "movie_id": 123,                       // Required
        "source_movie_id": 456,                // Required
        "model_name": "NCF"                    // Optional, defaults to "NCF"
    }

    Response:
    {
        "success": true,
        "data": { /* RecommendationHistory record */ },
        "error": null,
        "meta": {}
    }
    """
    try:
        body = json.loads(request.body)
    except json.JSONDecodeError as e:
        return api_error(f"Invalid JSON: {str(e)}", status=400)

    # Validate required fields
    required_fields = ['user_id', 'movie_id', 'source_movie_id']
    missing = [f for f in required_fields if f not in body]
    if missing:
        return api_error(f"Missing required fields: {', '.join(missing)}", status=400)

    user_id = body['user_id']
    movie_id = body['movie_id']
    source_movie_id = body['source_movie_id']
    model_name = body.get('model_name', 'NCF')

    # Validate user_id format (should be UUID-like)
    if not isinstance(user_id, str) or len(user_id) < 1:
        return api_error("user_id must be a non-empty string", status=400)

    # Validate movie IDs are integers
    try:
        movie_id = int(movie_id)
        source_movie_id = int(source_movie_id)
    except (ValueError, TypeError):
        return api_error("movie_id and source_movie_id must be integers", status=400)

    # Validate model_name
    if not isinstance(model_name, str) or len(model_name) > 20:
        return api_error("model_name must be a string with max 20 characters", status=400)

    # Create recommendation history record
    try:
        history = RecommendationHistory.objects.create(
            user_id=user_id,
            movie_id=movie_id,
            source_movie_id=source_movie_id,
            model_name=model_name
        )
    except Exception as e:
        return api_error(f"Failed to record recommendation: {str(e)}", status=500)

    return api_response(data=history.to_dict())


@require_http_methods(["GET"])
def get_recommendation_history(request):
    """GET /api/history/recommend/?user_id=<uuid>&page=1&limit=20

    Get recommendation history for a user.

    Query parameters:
    - user_id: Required, the client's UUID from WeChat storage
    - page: Optional, page number (default: 1)
    - limit: Optional, items per page (default: 20, max: 100)

    Response:
    {
        "success": true,
        "data": [
            {
                "id": 1,
                "user_id": "uuid-string",
                "movie_id": 123,
                "source_movie_id": 456,
                "model_name": "NCF",
                "timestamp": "2024-01-15T10:30:00+00:00",
                "movie": { /* Movie details */ }
            }
        ],
        "error": null,
        "meta": {
            "page": 1,
            "limit": 20,
            "total": 50,
            "pages": 3
        }
    }
    """
    user_id = request.GET.get('user_id')
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 20))

    # Validate user_id
    if not user_id:
        return api_error("user_id is required", status=400)

    # Validate pagination params
    if page < 1:
        return api_error("page must be >= 1", status=400)
    if limit < 1 or limit > 100:
        return api_error("limit must be between 1 and 100", status=400)

    # Get user's recommendation history
    history_queryset = RecommendationHistory.objects.filter(user_id=user_id).order_by('-timestamp')
    total = history_queryset.count()

    if total == 0:
        return paginated_response(
            data=[],
            page=page,
            limit=limit,
            total=0
        )

    # Apply pagination
    paginator = Paginator(history_queryset, limit)

    try:
        page_obj = paginator.page(page)
    except Exception:
        return api_error("Invalid page number", status=400)

    # Build response with movie details
    # Optimize: Batch fetch all movies to avoid N+1 queries
    movie_ids = [r.movie_id for r in page_obj.object_list]
    source_ids = [r.source_movie_id for r in page_obj.object_list]
    all_ids = list(set(movie_ids + source_ids))
    movies_map = {m.movie_id: m for m in Movie.objects.filter(movie_id__in=all_ids)}

    data = []
    for record in page_obj.object_list:
        record_data = record.to_dict(include_movie_data=False)

        # Include movie details from pre-fetched map
        movie = movies_map.get(record.movie_id)
        record_data['movie'] = movie.to_dict() if movie else None

        # Include source movie details from pre-fetched map
        source_movie = movies_map.get(record.source_movie_id)
        record_data['source_movie'] = source_movie.to_dict() if source_movie else None

        data.append(record_data)

    return paginated_response(
        data=data,
        page=page,
        limit=limit,
        total=total
    )
