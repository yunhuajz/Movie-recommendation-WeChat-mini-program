# Phase 7: WeChat Frontend - Research

**Researched:** 2026-03-23
**Domain:** WeChat Mini Program Development
**Confidence:** HIGH

## Summary

This research document covers the technical implementation details for enhancing the WeChat Mini Program with new features: genre filtering, model display, rankings, movie details, and recommendation history. The project uses native WeChat Mini Program development with WeUI components.

**Primary recommendation:** Use WeChat native APIs with WeUI components. Follow the established pattern in `movies.js` for API calls, implement UUID-based user identification via `wx.getStorageSync`, and use the tabbar component for rankings page navigation.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **Genre Filter Design (UI-01):** Dropdown picker pattern. API Flow: 1) Call `/api/genres/` on page load, 2) On selection call `/api/movies/genre/{genre}/?page=1`, 3) Refresh movie list with filtered results
- **Rankings Layout (UI-03):** WeUI `weui-tab` component with two tabs: "Popular" (sorted by rating count) and "Top Rated" (sorted by average rating, min 50 ratings)
- **User Identification (UI-05/06):** Client-generated UUID via `wx.setStorageSync('user_id', uuid)` - no login required
- **History Recording:** POST `/api/recommend/record/` with user_id, movie_id, source_movie_id, model_name

### Claude's Discretion
- Exact styling details (colors, spacing)
- Loading state designs
- Error handling UI (toast vs modal)
- Empty state illustrations/text
- Page transition animations

### Deferred Ideas (OUT OF SCOPE)
- Similar movies section on detail page
- User login/authentication
- Real-time updates
- Search functionality
- Pull-to-refresh
- Infinite scroll pagination
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| UI-01 | Homepage genre filter | Use WeUI picker component or custom dropdown. API: `/api/movies/genre/<genre>/` with pagination |
| UI-02 | Display model name on recommendations | Backend returns `model_name` in response. Show as badge/tag below results |
| UI-03 | Rankings page (popular + rating tabs) | WeUI `tabbar` component for tab switching. APIs: `/api/movies/top/popular/` and `/api/movies/top/rating/` |
| UI-04 | Movie detail page | Navigate with `wx.navigateTo`. API: `/api/movies/detail/<movie_id>/`. Display: title, year, genres, rating stats |
| UI-05 | Recommendation history page | Generate UUID on first launch (`wx.getStorageSync/setStorageSync`). API: `/api/history/recommend/?user_id=<uuid>` |
| UI-06 | Model tags in history | Backend returns `model_name` in history records. Style as colored badges (NCF = blue) |
</phase_requirements>

## Standard Stack

### Core
| Library/Technology | Version | Purpose | Why Standard |
|-------------------|---------|---------|--------------|
| WeChat Mini Program Framework | 2.x+ | Native development | Platform standard, no alternatives |
| WeUI | Built-in | UI component library | Official WeChat design system |
| wx.request | Native | HTTP API calls | Only HTTP client available |
| wx.getStorageSync | Native | Local data persistence | Standard for mini programs |

### Supporting
| Library/Technology | Version | Purpose | When to Use |
|-------------------|---------|---------|-------------|
| mp-badge (WeUI) | Built-in | Model tags, genre labels | Display model names in history |
| mp-tabbar (WeUI) | Built-in | Rankings tab switching | Popular vs Top Rated tabs |
| mp-cell (WeUI) | Built-in | Movie list items | Rankings and history lists |
| wx.showToast | Native | Loading/error feedback | API call feedback |
| wx.navigateTo | Native | Page navigation | Detail page, history page |

### WeUI Components Available
| Component | Path | Use Case |
|-----------|------|----------|
| tabbar | `weui-miniprogram/tabbar/` | Rankings page tab switching |
| cell | `weui-miniprogram/cell/` | Movie list items in rankings/history |
| cells | `weui-miniprogram/cells/` | Grouped list containers |
| badge | `weui-miniprogram/badge/` | Model tags, genre tags |
| loading | `weui-miniprogram/loading/` | Loading indicators |
| dialog | `weui-miniprogram/dialog/` | Error dialogs |
| toptips | `weui-miniprogram/toptips/` | Error/success messages |

## Architecture Patterns

### Recommended Page Structure
```
wechatdevs/
├── app.json                    # Update: add new pages to tabBar
├── app.js                      # Update: generate UUID on launch
├── pages/
│   ├── movies/
│   │   ├── movies.js           # Update: add genre filter, model display
│   │   ├── movies.wxml         # Update: add filter UI, model badge
│   │   └── movies.wxss         # Update: filter styles
│   ├── rank/                   # NEW: Rankings page
│   │   ├── rank.js
│   │   ├── rank.wxml
│   │   ├── rank.wxss
│   │   └── rank.json
│   ├── detail/                 # NEW: Movie detail page
│   │   ├── detail.js
│   │   ├── detail.wxml
│   │   ├── detail.wxss
│   │   └── detail.json
│   └── history/                # NEW: Recommendation history
│       ├── history.js
│       ├── history.wxml
│       ├── history.wxss
│       └── history.json
```

### Pattern 1: API Request with Error Handling
**What:** Standard wx.request pattern with success/fail callbacks
**When to use:** All backend API calls
**Example:**
```javascript
// Source: wechatdevs/pages/movies/movies.js (existing pattern)
wx.request({
  url: API_BASE_URL + '/api/movies/genre/Action/',
  method: 'get',
  data: { page: 1, limit: 20 },
  header: {
    'content-type': 'application/json'
  },
  success(res) {
    if (res.data.success) {
      that.setData({ movies: res.data.data });
    } else {
      wx.showToast({ title: res.data.error, icon: 'none' });
    }
  },
  fail(err) {
    wx.showToast({ title: 'Request failed', icon: 'none' });
  }
});
```

### Pattern 2: User ID Management
**What:** Generate and persist UUID for anonymous user tracking
**When to use:** First app launch, all history-related API calls
**Example:**
```javascript
// Source: CONTEXT.md decisions
// In app.js onLaunch
generateUserId: function() {
  let userId = wx.getStorageSync('user_id');
  if (!userId) {
    userId = this.generateUUID();
    wx.setStorageSync('user_id', userId);
  }
  this.globalData.userId = userId;
},

generateUUID: function() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    var r = Math.random() * 16 | 0;
    var v = c == 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
}
```

### Pattern 3: Tab Navigation for Rankings
**What:** Use WeUI tabbar component for Popular/Top Rated tabs
**When to use:** Rankings page with two views
**Example:**
```javascript
// Source: weui-miniprogram/tabbar/tabbar.js
Page({
  data: {
    tabs: [
      { text: 'Popular', iconPath: '/icon/popular.png', selectedIconPath: '/icon/popular_selected.png' },
      { text: 'Top Rated', iconPath: '/icon/star.png', selectedIconPath: '/icon/star_selected.png' }
    ],
    currentTab: 0
  },
  onTabChange: function(e) {
    const index = e.detail.index;
    this.setData({ currentTab: index });
    if (index === 0) {
      this.loadPopularMovies();
    } else {
      this.loadTopRatedMovies();
    }
  }
});
```

### Pattern 4: Page Navigation with Parameters
**What:** Navigate to detail page with movie_id parameter
**When to use:** Movie card tap → detail page
**Example:**
```javascript
// Navigate to detail page
wx.navigateTo({
  url: '/pages/detail/detail?movie_id=' + movieId
});

// In detail.js onLoad
onLoad: function(options) {
  const movieId = options.movie_id;
  this.loadMovieDetail(movieId);
}
```

### Pattern 5: Recommendation Recording
**What:** Record recommendation to history after successful API call
**When to use:** After getting recommendations from post_st_movies or post_of_movies
**Example:**
```javascript
// After successful recommendation
recordRecommendation: function(movieId, sourceMovieId, modelName) {
  const userId = wx.getStorageSync('user_id');
  wx.request({
    url: API_BASE_URL + '/api/recommend/record/',
    method: 'post',
    data: {
      user_id: userId,
      movie_id: movieId,
      source_movie_id: sourceMovieId,
      model_name: modelName
    },
    header: {
      'content-type': 'application/json'
    }
  });
}
```

### Anti-Patterns to Avoid
- **Synchronous API calls:** Always use async wx.request, never block UI
- **Storing sensitive data in storage:** Only store UUID, no passwords/tokens
- **Hardcoding API URLs:** Use constants like `API_BASE_URL`
- **Not handling API errors:** Always check res.data.success and handle fail callback
- **Mutating data directly:** Always use this.setData() for view updates

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| HTTP requests | Custom fetch wrapper | wx.request | Native, handles WeChat restrictions |
| UUID generation | Custom algorithm | Standard pattern shown above | Verified randomness |
| UI components | Custom CSS | WeUI components | Official, consistent, accessible |
| Storage | Custom cache | wx.get/setStorageSync | Platform-optimized |
| Toast messages | Custom modal | wx.showToast | Native look and feel |
| Tab navigation | Custom tabs | WeUI tabbar | Tested, handles edge cases |

**Key insight:** WeChat Mini Program environment is restricted - custom implementations often fail due to sandbox limitations. Use official APIs and WeUI components.

## Common Pitfalls

### Pitfall 1: Storage Size Limits
**What goes wrong:** Exceeding 10MB storage limit per mini program
**Why it happens:** Caching too much movie data locally
**How to avoid:** Only store user_id locally, fetch data from API each time
**Warning signs:** wx.setStorageSync throws errors

### Pitfall 2: HTTP vs HTTPS
**What goes wrong:** Development uses HTTP but production requires HTTPS
**Why it happens:** WeChat requires HTTPS for production
**How to avoid:** Configure API_BASE_URL from config, support both protocols
**Warning signs:** Request fails in production but works in development

### Pitfall 3: Page Stack Limit
**What goes wrong:** Only 10 pages can be in navigation stack
**Why it happens:** Deep navigation without using redirectTo
**How to avoid:** Use wx.redirectTo for non-linear navigation (rankings → detail)
**Warning signs:** Navigation fails silently after 10 pages

### Pitfall 4: setData Performance
**What goes wrong:** Large data updates cause UI lag
**Why it happens:** Updating entire movie list at once
**How to avoid:** Batch updates, use virtual list for long rankings
**Warning signs:** UI becomes unresponsive after loading data

### Pitfall 5: API Response Format Assumptions
**What goes wrong:** Code expects different response structure than backend returns
**Why it happens:** Backend returns `{success, data, error, meta}` envelope
**How to avoid:** Always check `res.data.success` before accessing `res.data.data`
**Warning signs:** "Cannot read property of undefined" errors

## Code Examples

### Genre Filter Implementation
```javascript
// Source: Based on existing movies.js pattern
Page({
  data: {
    genres: ['All', 'Action', 'Comedy', 'Drama', 'Horror', 'Romance', 'Sci-Fi'],
    selectedGenre: 'All',
    movies: []
  },

  onGenreChange: function(e) {
    const genre = this.data.genres[e.detail.value];
    this.setData({ selectedGenre: genre });
    this.loadMoviesByGenre(genre);
  },

  loadMoviesByGenre: function(genre) {
    const url = genre === 'All'
      ? API_BASE_URL + '/get_rand_movies/'
      : API_BASE_URL + '/api/movies/genre/' + genre + '/';

    wx.request({
      url: url,
      method: 'get',
      success: (res) => {
        if (res.data.success) {
          this.setData({ movies: res.data.data });
        }
      }
    });
  }
});
```

### Model Badge Display
```wxml
<!-- Source: Based on WeUI badge pattern -->
<view class="recommendation-result">
  <view class="model-badge">
    <mp-badge content="NCF Model" style="background-color: #07c160;" />
  </view>
</view>
```

### History List with Model Tags
```javascript
// Source: Based on CONTEXT.md API specification
Page({
  data: {
    history: [],
    modelColors: {
      'NCF': '#07c160',
      'SVD': '#fa5151',
      'LightGCN': '#10aeff'
    }
  },

  loadHistory: function() {
    const userId = wx.getStorageSync('user_id');
    wx.request({
      url: API_BASE_URL + '/api/history/recommend/?user_id=' + userId,
      success: (res) => {
        if (res.data.success) {
          this.setData({ history: res.data.data });
        }
      }
    });
  },

  getModelColor: function(modelName) {
    return this.data.modelColors[modelName] || '#999999';
  }
});
```

```wxml
<!-- History list template -->
<view class="history-list">
  <block wx:for="{{history}}" wx:key="id">
    <mp-cell
      title="{{item.movie.title}}"
      value="{{item.timestamp}}"
      footer="From: {{item.source_movie.title}}"
    >
      <view slot="footer">
        <mp-badge content="{{item.model_name}}"
                  style="background-color: {{modelColors[item.model_name]}}" />
      </view>
    </mp-cell>
  </block>
</view>
```

### TabBar Configuration Update
```json
// Source: app.json update pattern
{
  "pages": [
    "pages/movies/movies",
    "pages/rank/rank",
    "pages/history/history",
    "pages/detail/detail",
    "pages/index/index",
    "pages/logs/logs"
  ],
  "tabBar": {
    "list": [
      {
        "pagePath": "pages/movies/movies",
        "text": "Movies",
        "iconPath": "/icon/movie.png",
        "selectedIconPath": "/icon/movie_selected.png"
      },
      {
        "pagePath": "pages/rank/rank",
        "text": "Rankings",
        "iconPath": "/icon/rank.png",
        "selectedIconPath": "/icon/rank_selected.png"
      },
      {
        "pagePath": "pages/history/history",
        "text": "History",
        "iconPath": "/icon/history.png",
        "selectedIconPath": "/icon/history_selected.png"
      },
      {
        "pagePath": "pages/index/index",
        "text": "Mine",
        "iconPath": "/icon/user.png",
        "selectedIconPath": "/icon/user_selected.png"
      }
    ]
  }
}
```

## State of the Art

### WeChat Mini Program Best Practices (2024-2025)

| Old Approach | Current Approach | Impact |
|--------------|------------------|--------|
| wx.getUserInfo | button open-type="getUserInfo" | Privacy compliance |
| Synchronous storage | Async storage for large data | Better performance |
| Template-based | Component-based architecture | Reusability |
| Custom CSS | WeUI standard components | Consistency |

**API Response Format (Backend):**
All new APIs follow standardized envelope:
```json
{
  "success": true,
  "data": { ... },
  "error": null,
  "meta": { "page": 1, "limit": 20, "total": 100 }
}
```

## Open Questions

1. **Missing Genre List API**
   - What we know: Backend has `/api/movies/genre/<genre>/` endpoint
   - What's unclear: No dedicated `/api/genres/` endpoint to fetch all available genres
   - Recommendation: Frontend can hardcode genre list or backend needs to add endpoint

2. **Icon Assets for New TabBar Items**
   - What we know: Current icons at `/icon/movie.png`, `/icon/user.png`
   - What's unclear: Need rank.png and history.png icons
   - Recommendation: Use existing icons as placeholders or create simple icons

3. **Model Name in Recommendation Response**
   - What we know: Backend returns recommendations
   - What's unclear: Current API doesn't return model_name in response
   - Recommendation: Backend may need to add model_name to response for UI-02

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | WeChat Mini Program DevTools |
| Config file | `project.config.json` |
| Quick run command | DevTools simulator |
| Full suite command | Manual testing on device |

### Phase Requirements Test Map
| Req ID | Behavior | Test Type | Test Method |
|--------|----------|-----------|-------------|
| UI-01 | Genre filter changes movie list | Manual | Select genre, verify API call and results |
| UI-02 | Model name displays below recommendations | Manual | Get recommendations, verify model badge visible |
| UI-03 | Rankings tabs switch content | Manual | Tap Popular/Top Rated tabs, verify different lists |
| UI-04 | Movie detail shows correct info | Manual | Tap movie, verify detail page with correct data |
| UI-05 | History loads for user | Manual | View history page, verify records displayed |
| UI-06 | Model tags show in history | Manual | Verify colored badges with model names |

### Sampling Rate
- **Per task commit:** Test in DevTools simulator
- **Per wave merge:** Test on actual WeChat app
- **Phase gate:** Full manual testing of all 6 requirements

### Wave 0 Gaps
- [ ] Need to verify all API endpoints are accessible from WeChat
- [ ] Need icon assets for Rankings and History tabs
- [ ] Need to test on actual device (DevTools may differ from real WeChat)

## Sources

### Primary (HIGH confidence)
- `wechatdevs/pages/movies/movies.js` - Established API call patterns
- `wechatdevs/app.json` - Current page and tabBar configuration
- `wechatdevs/weui-miniprogram/` - Official WeUI component library
- `django/mysite/connTest/views.py` - Backend API implementations
- `django/mysite/connTest/urls.py` - API endpoint routing
- `.planning/phases/07-wechat-frontend/07-CONTEXT.md` - User decisions and constraints

### Secondary (MEDIUM confidence)
- WeChat Mini Program official documentation (training knowledge)
- WeUI component usage patterns from source code analysis

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Native WeChat APIs are the only option
- Architecture: HIGH - Clear patterns from existing codebase
- Pitfalls: MEDIUM - Based on common WeChat Mini Program issues

**Research date:** 2026-03-23
**Valid until:** 2026-06-23 (WeChat Mini Program APIs are stable)
