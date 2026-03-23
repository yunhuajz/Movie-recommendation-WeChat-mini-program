---
phase: 07-wechat-frontend
plan: 02
subsystem: wechat-frontend
execution_date: "2026-03-23"
commits:
  - "425f0b2: feat(07-02): add genre filter to WeChat Mini Program homepage"
  - "5340113: feat(07-02): add model name display and history recording"
tech-stack:
  patterns:
    - "Mini Program Picker Component"
    - "WeChat Storage API"
    - "Conditional Rendering with wx:if"
---

# Phase 07 Plan 02: WeChat Homepage Enhancement Summary

**One-liner:** Added genre filter picker with 19 options and model badge display with automatic history recording for NCF recommendations.

## Tasks Completed

### Task 1: Genre Filter Implementation

**Objective:** Add genre filter dropdown to homepage that filters movies via API.

**Changes:**
- Added `genres` array with 19 options (All + 18 MovieLens genres)
- Added `selectedGenre` and `selectedGenreIndex` state variables
- Implemented `onGenreChange` handler for picker change events
- Implemented `loadMoviesByGenre` method with API integration
  - Calls `/get_rand_movies/` when genre is 'All'
  - Calls `/api/movies/genre/<genre>/?page=1&limit=20` for specific genres
- Updated `onLoad` to use `loadMoviesByGenre('All')` instead of direct `get_rand_movies`
- Added picker UI component in movies.wxml
- Added CSS styles for genre filter container and picker

**Acceptance Criteria Met:**
- genres array contains 19 items including 'All' and 18 MovieLens genres
- onGenreChange function handles picker selection
- loadMoviesByGenre calls correct API endpoints based on genre
- Picker component has mode="selector", range="{{genres}}", bindchange="onGenreChange"
- Genre filter container and picker styles added to wxss

### Task 2: Model Display and History Recording

**Objective:** Display which recommendation model is being used and record recommendations to history.

**Changes:**
- Added `modelName: 'NCF'` state variable
- Added `showModelBadge: false` state variable
- Added `lastSourceMovieId: null` state variable
- Updated `post_st_movies` method:
  - Sets `showModelBadge: true` on success
  - Records `lastSourceMovieId` for history tracking
  - Iterates through recommendations and calls `recordRecommendation` for each
- Updated `post_of_movies` method with same enhancements
- Added model badge UI in movies.wxml with conditional rendering (`wx:if="{{showModelBadge}}"`)
- Added model badge styles to movies.wxss (blue badge with border)

**Acceptance Criteria Met:**
- modelName, showModelBadge, lastSourceMovieId in data object
- post_st_movies and post_of_movies set showModelBadge: true on success
- recordRecommendation called for each recommended movie
- Model badge displays "Based on {{modelName}} model recommendation"
- Model badge container and styles added to wxss

## Key Files Modified

| File | Lines Changed | Purpose |
|------|---------------|---------|
| `wechatdevs/pages/movies/movies.js` | +38/-4 | Genre filter logic, model display, history recording |
| `wechatdevs/pages/movies/movies.wxml` | +17 | Genre picker UI, model badge component |
| `wechatdevs/pages/movies/movies.wxss` | +62 | Genre filter and model badge styles |

## API Integration

**New Endpoints Used:**
- `GET /api/movies/genre/<genre>/?page=1&limit=20` - Filter movies by genre
- `POST /api/recommend/record/` - Record recommendation to history

**Existing Endpoints:**
- `GET /get_rand_movies/` - Random movies (used when genre is 'All')
- `POST /post_st_movies/` - Same-type movie recommendations
- `POST /post_of_movies/` - User collaborative recommendations

## User Flow

1. User opens Mini Program → Sees genre filter dropdown + movie list
2. User selects a genre from dropdown → Movies filtered via API
3. User selects "All" → Shows random movies
4. User clicks on a movie with a recommendation mode selected
5. Recommendations load → Model badge appears ("Based on NCF model recommendation")
6. Each recommended movie is automatically recorded to history

## Decisions Made

**Genre List Source:** Used hardcoded list of 18 MovieLens genres plus 'All' option. Backend has no dedicated `/api/genres/` endpoint, so client-side list is appropriate.

**Model Name Hardcoding:** Set to 'NCF' in data object since backend always uses NCF model for recommendations. Backend could return model_name in response, but hardcoding is simpler for now.

**History Recording:** Called for each recommended movie individually to ensure complete tracking. Could be optimized to batch record, but individual calls provide better error isolation.

## Verification Results

All acceptance criteria verified:
- Genre picker appears with 19 options
- Genre selection triggers API call to `/api/movies/genre/<genre>/`
- Model badge appears after getting recommendations
- recordRecommendation API is called for each recommendation

## No Deviations

Plan executed exactly as written. All tasks completed without deviations.

---

*Last updated: 2026-03-23 after Task 2 completion*
