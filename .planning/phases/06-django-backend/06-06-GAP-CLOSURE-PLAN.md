---
phase: 06-django-backend
plan: 06
type: execute
wave: 1
depends_on: []
files_modified:
  - django/mysite/connTest/recommender/registry.py
  - django/mysite/connTest/recommender/ncf_recommender.py
autonomous: true
gap_closure: true
requirements:
  - API-09
must_haves:
  truths:
    - "NCF model loads correctly from models/ncf_model.pth"
    - "NCFRecommender returns actual movie titles and genres from Movie model"
  artifacts:
    - path: "django/mysite/connTest/recommender/registry.py"
      provides: "Correct path resolution with 4 parent dirs instead of 5"
      line_change: "34: '..' x5 → '..' x4"
    - path: "django/mysite/connTest/recommender/ncf_recommender.py"
      provides: "Correct path resolution and Movie model queries"
      line_changes: "10: '..' x5 → '..' x4; 100, 168: placeholder → Movie.objects.get query"
  key_links:
    - from: "ncf_recommender.py"
      to: "Movie model"
      via: "from connTest.models import Movie"
      pattern: "Movie.objects.get(pk=mid)"
---

<objective>
Fix critical gaps in Django NCF recommender that prevent model loading and return placeholder data.

Purpose: The NCF recommender cannot load the model file due to a path resolution bug, and returns placeholder movie titles instead of querying the database. This blocks API-09 requirement completion.

Output: Fixed registry.py and ncf_recommender.py with correct paths and Movie model integration.
</objective>

<execution_context>
@C:/Users/24841/.claude/get-shit-done/workflows/execute-plan.md
</execution_context>

<context>
@.planning/phases/06-django-backend/06-VERIFICATION.md
@django/mysite/connTest/recommender/registry.py
@django/mysite/connTest/recommender/ncf_recommender.py
@django/mysite/connTest/models.py

## Gap Summary

From VERIFICATION.md:

**Gap 1 - Path Resolution Bug (BLOCKER)**
- Truth: "NCF model loads correctly from models/ncf_model.pth"
- Status: failed
- Reason: Path resolution bug in registry.py and ncf_recommender.py - goes up 5 parent directories instead of 4
- Artifacts:
  - registry.py line 34: `'..', '..', '..', '..', '..'` should be `'..', '..', '..', '..'`
  - ncf_recommender.py line 10: `'..', '..', '..', '..', '..'` should be `'..', '..', '..', '..'`

**Gap 2 - Placeholder Data (WARNING)**
- Truth: "NCFRecommender returns actual movie titles and genres from Movie model"
- Status: failed
- Reason: recommend_for_movie() and recommend_similar_movies() return placeholder titles 'Movie {mid}' and empty genres
- Artifacts:
  - ncf_recommender.py line 100: `'title': f"Movie {mid}"` should query Movie model
  - ncf_recommender.py line 168: `'title': f"Movie {mid}"` should query Movie model
- Missing:
  - Import Movie model in ncf_recommender.py
  - Query Movie.objects.get(pk=mid) to get actual title and genres

## Movie Model Interface

From models.py:
```python
class Movie(models.Model):
    movie_id = models.IntegerField(primary_key=True)
    title = models.CharField(max_length=200)
    year = models.IntegerField(null=True, blank=True)
    genres = models.ManyToManyField(Genre, related_name='movies')

    def to_dict(self, include_genres=True):
        data = {
            'movie_id': self.movie_id,
            'title': self.title,
            'year': self.year,
        }
        if include_genres:
            data['genres'] = [g.name for g in self.genres.all()]
        return data
```
</context>

<tasks>

<task type="auto">
  <name>Task 1: Fix path resolution in registry.py</name>
  <files>django/mysite/connTest/recommender/registry.py</files>
  <read_first>
    - django/mysite/connTest/recommender/registry.py (read lines 30-40)
  </read_first>
  <action>
    Edit line 34 in registry.py to use 4 parent directories instead of 5.

    Current code (line 34):
    ```python
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
    ```

    Change to:
    ```python
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
    ```

    WHY: The file is at django/mysite/connTest/recommender/registry.py
    - 1st '..' -> django/mysite/connTest/recommender/
    - 2nd '..' -> django/mysite/connTest/
    - 3rd '..' -> django/mysite/
    - 4th '..' -> django/
    - 5th '..' (WRONG) -> goes above project root

    Path should be: 4 parent dirs to reach project root where models/ncf_model.pth exists.
  </action>
  <verify>
    <automated>grep -n "'\.\.'), \?'\.\.'), \?'\.\.'), \?'\.\.'), \?'\.\.')" django/mysite/connTest/recommender/registry.py || echo "Path fixed - no 5-parent pattern found"</automated>
  </verify>
  <done>
    - Line 34 has exactly 4 '..', not 5
    - grep for 5 consecutive '..' returns empty
  </done>
</task>

<task type="auto">
  <name>Task 2: Fix path resolution in ncf_recommender.py</name>
  <files>django/mysite/connTest/recommender/ncf_recommender.py</files>
  <read_first>
    - django/mysite/connTest/recommender/ncf_recommender.py (read lines 1-15)
  </read_first>
  <action>
    Edit line 10 in ncf_recommender.py to use 4 parent directories instead of 5.

    Current code (line 10):
    ```python
    PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
    ```

    Change to:
    ```python
    PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
    ```

    WHY: Same path calculation error as registry.py. Must use 4 parent dirs from recommender/ location.
  </action>
  <verify>
    <automated>grep -n "'\.\.'), \?'\.\.'), \?'\.\.'), \?'\.\.'), \?'\.\.')" django/mysite/connTest/recommender/ncf_recommender.py || echo "Path fixed - no 5-parent pattern found"</automated>
  </verify>
  <done>
    - Line 10 has exactly 4 '..', not 5
    - grep for 5 consecutive '..' returns empty
  </done>
</task>

<task type="auto">
  <name>Task 3: Import Movie model and fix placeholder data in recommend_for_movie</name>
  <files>django/mysite/connTest/recommender/ncf_recommender.py</files>
  <read_first>
    - django/mysite/connTest/recommender/ncf_recommender.py (read lines 1-20, 90-110)
    - django/mysite/connTest/models.py (read Movie model definition)
  </read_first>
  <action>
    1. Add import for Movie model after the learning module import (around line 14):
    ```python
    from connTest.models import Movie
    ```

    2. Replace the placeholder data block at lines 96-103 in recommend_for_movie() method.

    Current code (lines 96-103):
    ```python
        results = []
        for mid, score in top_movies:
            results.append({
                'movie_id': mid,
                'title': f"Movie {mid}",  # Placeholder - will use Movie model later
                'genres': [],
                'predicted_rating': round(score, 2)
            })
    ```

    Change to:
    ```python
        results = []
        for mid, score in top_movies:
            try:
                movie = Movie.objects.get(pk=mid)
                title = movie.title
                genres = [g.name for g in movie.genres.all()]
            except Movie.DoesNotExist:
                title = f"Movie {mid}"
                genres = []
            results.append({
                'movie_id': mid,
                'title': title,
                'genres': genres,
                'predicted_rating': round(score, 2)
            })
    ```

    WHY: The Movie model exists in the database (3,883 movies imported via migration). Query it for actual titles and genres. Use try/except for defensive programming in case a movie ID is not in the database.
  </action>
  <verify>
    <automated>grep -n "from connTest.models import Movie" django/mysite/connTest/recommender/ncf_recommender.py</automated>
    <automated>grep -n "Movie.objects.get(pk=mid)" django/mysite/connTest/recommender/ncf_recommender.py | wc -l | grep -q "2" &amp;&amp; echo "Movie query found in both methods"</automated>
  </verify>
  <done>
    - Import statement "from connTest.models import Movie" exists
    - Lines 96-103 use Movie.objects.get(pk=mid) with try/except
    - No more f"Movie {mid}" placeholder in recommend_for_movie
  </done>
</task>

<task type="auto">
  <name>Task 4: Fix placeholder data in recommend_similar_movies</name>
  <files>django/mysite/connTest/recommender/ncf_recommender.py</files>
  <read_first>
    - django/mysite/connTest/recommender/ncf_recommender.py (read lines 160-175)
  </read_first>
  <action>
    Replace the placeholder data block at lines 163-171 in recommend_similar_movies() method.

    Current code (lines 163-171):
    ```python
        results = []
        for mid, similarity in top_movies:
            results.append({
                'movie_id': mid,
                'title': f"Movie {mid}",  # Placeholder - will use Movie model later
                'genres': [],
                'similarity_score': round(similarity, 4)
            })
    ```

    Change to:
    ```python
        results = []
        for mid, similarity in top_movies:
            try:
                movie = Movie.objects.get(pk=mid)
                title = movie.title
                genres = [g.name for g in movie.genres.all()]
            except Movie.DoesNotExist:
                title = f"Movie {mid}"
                genres = []
            results.append({
                'movie_id': mid,
                'title': title,
                'genres': genres,
                'similarity_score': round(similarity, 4)
            })
    ```

    WHY: Same pattern as recommend_for_movie. Query the Movie model for actual data, fallback to placeholder only if movie not found.
  </action>
  <verify>
    <automated>grep -A5 "for mid, similarity in top_movies:" django/mysite/connTest/recommender/ncf_recommender.py | grep -q "Movie.objects.get" &amp;&amp; echo "Movie query found in recommend_similar_movies"</automated>
    <automated>grep -c "f\"Movie {mid}\"" django/mysite/connTest/recommender/ncf_recommender.py || echo "0 placeholders remaining"</automated>
  </verify>
  <done>
    - Lines 163-171 use Movie.objects.get(pk=mid) with try/except
    - No f"Movie {mid}" placeholder remaining in file (except in fallback)
    - Both recommend_for_movie and recommend_similar_movies query Movie model
  </done>
</task>

</tasks>

<verification>
After all tasks complete:

1. **Path verification** - Confirm both files use 4 parent directories:
   ```bash
   grep -n "'\.\.'), \?'\.\.'), \?'\.\.'), \?'\.\.'), \?'\.\.')" django/mysite/connTest/recommender/*.py && echo "FAIL: Found 5-parent paths" || echo "PASS: No 5-parent paths"
   ```

2. **Movie model integration** - Confirm Movie model is imported and used:
   ```bash
   grep -q "from connTest.models import Movie" django/mysite/connTest/recommender/ncf_recommender.py && echo "PASS: Movie model imported" || echo "FAIL: Movie model not imported"
   grep -c "Movie.objects.get(pk=mid)" django/mysite/connTest/recommender/ncf_recommender.py | grep -q "2" && echo "PASS: Movie query in both methods" || echo "FAIL: Missing Movie queries"
   ```

3. **No placeholders in primary flow** - Confirm actual queries are used:
   ```bash
   grep -c "except Movie.DoesNotExist:" django/mysite/connTest/recommender/ncf_recommender.py | grep -q "2" && echo "PASS: Exception handling in both methods" || echo "FAIL: Missing exception handling"
   ```
</verification>

<success_criteria>
1. registry.py line 34 uses exactly 4 '..' parent directories
2. ncf_recommender.py line 10 uses exactly 4 '..' parent directories
3. ncf_recommender.py imports Movie model from connTest.models
4. recommend_for_movie() queries Movie.objects.get(pk=mid) with try/except
5. recommend_similar_movies() queries Movie.objects.get(pk=mid) with try/except
6. Both methods return actual title and genres from database (with fallback)
</success_criteria>

<output>
After completion, create `.planning/phases/06-django-backend/06-06-GAP-CLOSURE-SUMMARY.md`
</output>
