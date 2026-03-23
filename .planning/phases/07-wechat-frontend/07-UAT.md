---
status: testing
phase: 07-wechat-frontend
source:
  - 07-01-SUMMARY.md
  - 07-02-SUMMARY.md
  - 07-03-SUMMARY.md
  - 07-04-SUMMARY.md
  - 07-05-SUMMARY.md
started: "2026-03-23T10:00:00Z"
updated: "2026-03-23T10:00:00Z"
---

## Current Test

number: 1
name: "App Launch and TabBar Navigation"
expected: |
  Open the WeChat Mini Program in developer tools. The app launches without errors.
  The tabBar at the bottom shows 4 tabs: Movies, Rankings, History, Mine.
  Tapping each tab switches to the corresponding page.
awaiting: user response

## Tests

### 1. App Launch and TabBar Navigation
expected: |
  Open the WeChat Mini Program in developer tools. The app launches without errors.
  The tabBar at the bottom shows 4 tabs: Movies, Rankings, History, Mine.
  Tapping each tab switches to the corresponding page.
result: pending

### 2. Genre Filter on Homepage
expected: |
  On the Movies page, a dropdown picker shows "All" genres by default.
  Tapping the picker opens a list with 19 options (All + 18 MovieLens genres).
  Selecting a genre (e.g., "Action") filters the movie list via API.
  Selecting "All" shows random movies.
result: pending

### 3. Recommendation with Model Badge
expected: |
  Select a recommendation mode (e.g., "同类型电影"), then tap a movie.
  After recommendations load, a blue badge appears saying "Based on NCF model recommendation".
result: pending

### 4. Rankings Page - Popular Tab
expected: |
  Tap the "Rankings" tab. The page shows a tab bar with "Popular" selected.
  A list of movies displays with rank numbers (1, 2, 3...), showing title, genres, and rating count.
  Movies are sorted by number of ratings (most first).
result: pending

### 5. Rankings Page - Top Rated Tab
expected: |
  On the Rankings page, tap "Top Rated" tab.
  Movies are sorted by average rating (highest first), minimum 50 ratings.
  Each movie shows average rating and rating count.
result: pending

### 6. Movie Detail Page Navigation
expected: |
  Tap any movie card in Rankings or Movies page.
  The app navigates to the Detail page showing:
  - Movie title (large, bold)
  - Release year
  - Genre tags (pills/chips)
  - Average rating with star visualization
  - Number of ratings
  - Rating distribution bars (1-5 stars)
result: pending

### 7. Back Navigation from Detail
expected: |
  On the Detail page, tap the back button or system back.
  Returns to the previous page (Movies or Rankings) without errors.
result: pending

### 8. History Page - Empty State
expected: |
  Tap the "History" tab. If no history exists, shows a friendly empty state message.
result: pending

### 9. History Page - With Records
expected: |
  After getting some recommendations, tap the "History" tab.
  Shows a list of recommended movies with:
  - Movie title and genres
  - Colored model badge (NCF = blue, SVD = red, LightGCN = cyan)
  - Source movie reference ("From: X")
  - Relative timestamp (e.g., "5 minutes ago")
result: pending

### 10. History Pagination
expected: |
  If history has more than 20 items, a "Load more" button appears at bottom.
  Tapping it loads the next 20 history records.
result: pending

## Summary

total: 10
passed: 0
issues: 0
pending: 10
skipped: 0

## Gaps

[none yet]
