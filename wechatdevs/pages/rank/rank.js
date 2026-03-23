// pages/rank/rank.js
const API_BASE_URL = 'http://127.0.0.1:8000/connTest';

Page({
  data: {
    // Tab configuration
    tabs: [
      { text: 'Popular', value: 0 },
      { text: 'Top Rated', value: 1 }
    ],
    currentTab: 0,

    // Movie lists for each tab
    popularMovies: [],
    topRatedMovies: [],

    // Loading states
    loadingPopular: false,
    loadingTopRated: false
  },

  onLoad: function(options) {
    // Load popular movies by default
    this.loadPopularMovies();
  },

  onShow: function() {
    // Refresh current tab when page shows
    if (this.data.currentTab === 0) {
      this.loadPopularMovies();
    } else {
      this.loadTopRatedMovies();
    }
  },

  // Tab change handler
  onTabChange: function(e) {
    const index = e.detail.index;
    this.setData({ currentTab: index });

    if (index === 0 && this.data.popularMovies.length === 0) {
      this.loadPopularMovies();
    } else if (index === 1 && this.data.topRatedMovies.length === 0) {
      this.loadTopRatedMovies();
    }
  },

  // Load popular movies (sorted by rating count)
  loadPopularMovies: function() {
    var that = this;
    this.setData({ loadingPopular: true });

    wx.request({
      url: API_BASE_URL + '/api/movies/top/popular/?page=1&limit=20',
      method: 'get',
      header: { 'content-type': 'application/json' },
      success: function(res) {
        if (res.data && res.data.success) {
          that.setData({
            popularMovies: res.data.data || []
          });
        } else {
          console.error('Failed to load popular movies:', res.data);
          wx.showToast({
            title: 'Failed to load',
            icon: 'none'
          });
        }
      },
      fail: function(err) {
        console.error('Request failed:', err);
        wx.showToast({
          title: 'Network error',
          icon: 'none'
        });
      },
      complete: function() {
        that.setData({ loadingPopular: false });
      }
    });
  },

  // Load top rated movies (sorted by average rating, min 50 ratings)
  loadTopRatedMovies: function() {
    var that = this;
    this.setData({ loadingTopRated: true });

    wx.request({
      url: API_BASE_URL + '/api/movies/top/rating/?page=1&limit=20',
      method: 'get',
      header: { 'content-type': 'application/json' },
      success: function(res) {
        if (res.data && res.data.success) {
          that.setData({
            topRatedMovies: res.data.data || []
          });
        } else {
          console.error('Failed to load top rated movies:', res.data);
          wx.showToast({
            title: 'Failed to load',
            icon: 'none'
          });
        }
      },
      fail: function(err) {
        console.error('Request failed:', err);
        wx.showToast({
          title: 'Network error',
          icon: 'none'
        });
      },
      complete: function() {
        that.setData({ loadingTopRated: false });
      }
    });
  },

  // Navigate to movie detail
  onMovieTap: function(e) {
    const movieId = e.currentTarget.dataset.movieId;
    wx.navigateTo({
      url: '/pages/detail/detail?movie_id=' + movieId
    });
  }
});
