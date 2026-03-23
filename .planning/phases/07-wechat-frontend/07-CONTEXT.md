# Phase 7: WeChat Frontend - Context

**Gathered:** 2026-03-22
**Status:** Ready for planning

<domain>
## Phase Boundary

Enhance the WeChat Mini Program with new features: type filtering, rankings, movie details, and recommendation history. Connect to the Django backend APIs built in Phase 6.

**Scope includes:**
- UI-01: Homepage genre filter
- UI-02: Display model name on recommendations
- UI-03: Rankings page (popular + rating tabs)
- UI-04: Movie detail page
- UI-05: Recommendation history page
- UI-06: Model tags in history

**Scope excludes:**
- Similar movies section on detail page (deferred)
- User login/authentication (out of scope per PROJECT.md)
- Real-time updates

</domain>

<decisions>
## Implementation Decisions

### Genre Filter Design (UI-01)
- **UI Pattern:** Dropdown picker (compact, minimal screen space)
- **API Flow:**
  1. Call `/api/genres/` to fetch genre list on page load
  2. On selection, call `/api/movies/genre/{genre}/?page=1`
  3. Refresh movie list with filtered results
- **Default state:** Show all movies or "All Genres" option

### Rankings Layout (UI-03)
- **UI Pattern:** Top tab switcher using WeUI's `weui-tab` component
- **Tab 1:** "Popular" — sorted by rating count (most ratings)
- **Tab 2:** "Top Rated" — sorted by average rating (min 50 ratings)
- **API Endpoints:**
  - `/api/movies/top/popular/?page=1`
  - `/api/movies/top/rating/?page=1`
- **Pagination:** Load more on scroll (infinite scroll or load more button)

### Movie Detail Content (UI-04)
- **Display fields:**
  - Title
  - Year
  - Genre tags (styled as pills/chips)
  - Average rating (with star visualization)
  - Number of ratings
- **API Endpoint:** `/api/movies/detail/<movie_id>/`
- **Navigation:** Tap movie card → navigate to detail page
- **Deferred:** Similar movies section (can be added later)

### User Identification (UI-05/06)
- **Method:** Client-generated UUID (no login required)
- **Implementation:**
  1. On first app launch: generate UUID via `wx.setStorageSync('user_id', uuid)`
  2. Retrieve with `wx.getStorageSync('user_id')` for API calls
  3. Send `user_id` in all history-related requests
- **Privacy:** No personal data, demo-friendly
- **History API:**
  - Record: POST `/api/recommend/record/` with user_id, movie_id, source_movie_id, model_name
  - Query: GET `/api/history/recommend/?user_id=<uuid>&page=1`

### Model Name Display (UI-02, UI-06)
- **Location:** Below recommendation results and in history list
- **Format:** "Based on NCF model recommendation"
- **History tags:** Show model name as colored tag/badge (NCF = blue)
- **API:** Backend returns `model_name` in recommendation responses

### Claude's Discretion
- Exact styling details (colors, spacing)
- Loading state designs
- Error handling UI (toast vs modal)
- Empty state illustrations/text
- Page transition animations

</decisions>

<specifics>
## Specific Ideas

- Use WeUI components for consistency: tabs, cells, badges, dialogs
- Genre dropdown should be searchable if genre list is long
- Rating stars: visualize 1-5 scale with half-star support
- History page: group by date (Today, Yesterday, Earlier)
- Model tags: different colors for different models (NCF = blue, future models = other colors)

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Backend API Documentation
- `django/mysite/connTest/views.py` — All API endpoint implementations
- `django/mysite/connTest/urls.py` — URL routing for all endpoints
- `django/mysite/connTest/utils.py` — API response format utilities

### Existing WeChat Mini Program Code
- `wechatdevs/app.json` — Current page configuration
- `wechatdevs/app.js` — App lifecycle and global data
- `wechatdevs/pages/movies/movies.js` — Current movie page logic
- `wechatdevs/pages/movies/movies.wxml` — Current movie page template
- `wechatdevs/pages/movies/movies.wxss` — Current movie page styles

### WeUI Component Library
- `wechatdevs/weui-miniprogram/tabbar/` — Tab component for rankings
- `wechatdevs/weui-miniprogram/cell/` — List item component
- `wechatdevs/weui-miniprogram/badge/` — Tag/badge component
- `wechatdevs/weui-miniprogram/loading/` — Loading indicator

### Django Models (for reference)
- `django/mysite/connTest/models.py` — Movie, Genre, RecommendationHistory models

### Requirements
- `.planning/ROADMAP.md` — Phase 7 requirements (UI-01~06)
- `.planning/phases/06-django-backend/06-CONTEXT.md` — Backend API design decisions

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- **WeUI components:** tabbar, cell, badge, loading already available in `weui-miniprogram/`
- **API utility pattern:** Current `movies.js` uses `wx.request` with callbacks
- **Movie card component:** Existing `.movie-container` style can be reused

### Established Patterns
- **Navigation:** `wx.navigateTo` for page navigation
- **Storage:** `wx.getStorageSync`/`wx.setStorageSync` for local data
- **API base URL:** `http://127.0.0.1:8000/connTest` (may need HTTPS for production)
- **Data binding:** `this.setData()` pattern for updating view

### Integration Points
- **New pages to create:**
  - `pages/rank/rank` — Rankings page with tabs
  - `pages/detail/detail` — Movie detail page
  - `pages/history/history` — Recommendation history page
- **app.json updates:** Add new pages to `pages` array and `tabBar` list
- **History recording:** Call POST `/api/recommend/record/` after each recommendation

### API Response Format
Backend returns standardized envelope:
```json
{
  "success": true,
  "data": { ... },
  "error": null,
  "meta": { "page": 1, "limit": 20, "total": 100 }
}
```

</code_context>

<deferred>
## Deferred Ideas

- Similar movies section on detail page — can be added later using `recommend_similar_movies` API
- User login/authentication — out of scope per PROJECT.md
- Search functionality — dataset limitation (English movie names)
- Pull-to-refresh — can be added if needed
- Infinite scroll pagination — implement if performance requires

</deferred>

---

*Phase: 07-wechat-frontend*
*Context gathered: 2026-03-22*
