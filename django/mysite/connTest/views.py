from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from . import my_data
import os
from django.conf import settings
import json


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


def get_rand_movies(request):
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

def get_this_movie(request):
    movie_id = request.POST['movie_id']
    movie_id = int(movie_id)
    this_movie_data = my_data.get_a_movie(settings.PROJECT_ROOT,movie_id)
    results = {}
    result = {}
    result['movie_id'] = this_movie_data[0]
    result['movie_name'] = this_movie_data[1]
    result['movie_genres'] = this_movie_data[2]
    results["0"] = result
    results = json.dumps(results)
    return HttpResponse(results)

def post_st_movies(request):
    movie_id = request.POST['movie_id']
    movie_id = int(movie_id)
    st_movies_list = my_data.recommend_same_type_movie(settings.PROJECT_ROOT,movie_id)
    results = {}
    for i in range(5):
        result = {}
        result['movie_id'] = st_movies_list[i][0]
        result['movie_name'] = st_movies_list[i][1]
        result['movie_genres'] = st_movies_list[i][2]
        results[str(i)] = result
    results = json.dumps(results)
    return HttpResponse(results)


def post_of_movies(request):
    movie_id = request.POST['movie_id']
    movie_id = int(movie_id)
    of_movies_list = my_data.recommend_other_favorite_movie(settings.PROJECT_ROOT,movie_id)
    results = {}
    for i in range(5):
        result = {}
        result['movie_id'] = of_movies_list[i][0]
        result['movie_name'] = of_movies_list[i][1]
        result['movie_genres'] = of_movies_list[i][2]
        results[str(i)] = result
    results = json.dumps(results)
    return HttpResponse(results)


# Recommendation History API endpoints
import uuid
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import RecommendationHistory, Movie
from .utils import api_response, api_error, paginated_response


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
    from django.core.paginator import Paginator
    paginator = Paginator(history_queryset, limit)

    try:
        page_obj = paginator.page(page)
    except Exception:
        return api_error("Invalid page number", status=400)

    # Build response with movie details
    data = []
    for record in page_obj.object_list:
        record_data = record.to_dict(include_movie_data=False)

        # Include movie details
        try:
            movie = Movie.objects.get(pk=record.movie_id)
            record_data['movie'] = movie.to_dict()
        except Movie.DoesNotExist:
            record_data['movie'] = None

        # Include source movie details
        try:
            source_movie = Movie.objects.get(pk=record.source_movie_id)
            record_data['source_movie'] = source_movie.to_dict()
        except Movie.DoesNotExist:
            record_data['source_movie'] = None

        data.append(record_data)

    return paginated_response(
        data=data,
        page=page,
        limit=limit,
        total=total
    )