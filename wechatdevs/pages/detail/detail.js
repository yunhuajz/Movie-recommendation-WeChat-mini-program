// pages/detail/detail.js
const API_BASE_URL = 'http://127.0.0.1:8000/connTest';

Page({
  data: {
    movieId: null,
    movie: null,
    loading: true,
    error: null
  },

  onLoad: function(options) {
    const movieId = options.movie_id;
    if (!movieId) {
      this.setData({
        error: 'No movie ID provided',
        loading: false
      });
      return;
    }

    const parsedMovieId = parseInt(movieId, 10);
    if (isNaN(parsedMovieId)) {
      this.setData({
        error: 'Invalid movie ID',
        loading: false
      });
      return;
    }

    this.setData({ movieId: parsedMovieId });
    this.loadMovieDetail(parsedMovieId);
  },

  loadMovieDetail: function(movieId) {
    var that = this;
    this.setData({ loading: true, error: null });

    wx.request({
      url: API_BASE_URL + '/api/movies/detail/' + movieId + '/',
      method: 'get',
      header: { 'content-type': 'application/json' },
      success: function(res) {
        if (res.data && res.data.success) {
          that.setData({
            movie: res.data.data,
            loading: false
          });
        } else if (res.data && res.data.error) {
          that.setData({
            error: res.data.error,
            loading: false
          });
        } else {
          that.setData({
            error: 'Failed to load movie details',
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

  // Calculate percentage for rating distribution bar
  getRatingPercentage: function(count, total) {
    if (!total || total === 0) return 0;
    return Math.round((count / total) * 100);
  },

  // Retry loading
  onRetry: function() {
    if (this.data.movieId) {
      this.loadMovieDetail(this.data.movieId);
    }
  },

  // Navigate back
  onBack: function() {
    wx.navigateBack();
  }
});
