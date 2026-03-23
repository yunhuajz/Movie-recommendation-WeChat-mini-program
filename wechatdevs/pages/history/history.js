// pages/history/history.js
const API_BASE_URL = 'http://127.0.0.1:8000/connTest';

Page({
  data: {
    history: [],
    loading: false,
    error: null,
    hasMore: false,
    currentPage: 1,

    // Model colors for badges
    modelColors: {
      'NCF': '#1890ff',
      'SVD': '#fa5151',
      'LightGCN': '#10aeff'
    }
  },

  onLoad: function(options) {
    this.loadHistory();
  },

  onShow: function() {
    // Refresh history when page shows
    this.loadHistory();
  },

  // Format timestamp for display
  formatTimestamp: function(timestamp) {
    if (!timestamp) return '';
    var date = new Date(timestamp);
    var now = new Date();
    var diff = now - date;

    // Less than 24 hours
    if (diff < 24 * 60 * 60 * 1000) {
      var hours = Math.floor(diff / (60 * 60 * 1000));
      if (hours < 1) {
        var minutes = Math.floor(diff / (60 * 1000));
        return minutes + ' minutes ago';
      }
      return hours + ' hours ago';
    }

    // Less than 7 days
    if (diff < 7 * 24 * 60 * 60 * 1000) {
      var days = Math.floor(diff / (24 * 60 * 60 * 1000));
      return days + ' days ago';
    }

    // Format as date
    var year = date.getFullYear();
    var month = (date.getMonth() + 1).toString().padStart(2, '0');
    var day = date.getDate().toString().padStart(2, '0');
    return year + '-' + month + '-' + day;
  },

  // Load recommendation history
  loadHistory: function(page) {
    var that = this;
    page = page || 1;

    var userId = wx.getStorageSync('user_id');
    if (!userId) {
      this.setData({
        error: 'No user ID found. Please restart the app.',
        loading: false
      });
      return;
    }

    this.setData({ loading: true, error: null });

    wx.request({
      url: API_BASE_URL + '/api/history/recommend/?user_id=' + encodeURIComponent(userId) + '&page=' + page + '&limit=20',
      method: 'get',
      header: { 'content-type': 'application/json' },
      success: function(res) {
        if (res.data && res.data.success) {
          var historyData = res.data.data || [];

          // Format timestamps
          historyData = historyData.map(function(item) {
            return Object.assign({}, item, {
              formattedTime: that.formatTimestamp(item.timestamp)
            });
          });

          var meta = res.data.meta || {};
          var hasMore = page < (meta.pages || 1);

          that.setData({
            history: page === 1 ? historyData : that.data.history.concat(historyData),
            hasMore: hasMore,
            currentPage: page,
            loading: false
          });
        } else {
          that.setData({
            error: res.data && res.data.error ? res.data.error : 'Failed to load history',
            loading: false
          });
        }
      },
      fail: function(err) {
        console.error('Request failed:', err);
        that.setData({
          error: 'Network error. Please check your connection.',
          loading: false
        });
      }
    });
  },

  // Load more history
  loadMore: function() {
    if (this.data.hasMore && !this.data.loading) {
      this.loadHistory(this.data.currentPage + 1);
    }
  },

  // Get color for model badge
  getModelColor: function(modelName) {
    return this.data.modelColors[modelName] || '#999999';
  },

  // Navigate to movie detail
  onMovieTap: function(e) {
    var movieId = e.currentTarget.dataset.movieId;
    if (movieId) {
      wx.navigateTo({
        url: '/pages/detail/detail?movie_id=' + movieId
      });
    }
  },

  // Retry loading
  onRetry: function() {
    this.setData({ currentPage: 1 });
    this.loadHistory(1);
  }
});
