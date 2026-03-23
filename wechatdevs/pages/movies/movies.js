const app = getApp();

Page({

  /**
   * 页面的初始数据
   */
  data: {
    // 电影相关信息
    movies: null,
    // 推荐方式
    recommend_mode: null,
    // 推荐方式选择信息
    recommend_mode_list: [{
      name: "同类型电影", value: 0, checked: "false"
    },
    {
      name: "看过这个的还喜欢看", value: 1, checked: "true"
    }],
    // 流派筛选
    genres: ['All', 'Action', 'Adventure', 'Animation', "Children's", 'Comedy', 'Crime', 'Documentary', 'Drama', 'Fantasy', 'Film-Noir', 'Horror', 'Musical', 'Mystery', 'Romance', 'Sci-Fi', 'Thriller', 'War', 'Western'],
    selectedGenre: 'All',
    selectedGenreIndex: 0,
    // 模型显示
    modelName: 'NCF',
    showModelBadge: false,
    lastSourceMovieId: null
  },

  // 页面单选按钮逻辑功能函数，选择推荐方式时触发
  radioChange: function (e) {
    // 用所择的单选按钮的值给推荐方式变量赋值
    this.setData({ recommend_mode: e.detail.value })
    console.log(this.data.recommend_mode)
  },

  // 流派选择变化处理函数
  onGenreChange: function(e) {
    const index = e.detail.value;
    const genre = this.data.genres[index];
    this.setData({
      selectedGenre: genre,
      selectedGenreIndex: index
    });
    this.loadMoviesByGenre(genre);
  },

  // 根据流派加载电影
  loadMoviesByGenre: function(genre) {
    var that = this;
    var url = app.globalData.apiBaseUrl;

    if (genre === 'All') {
      url += '/get_rand_movies/';
    } else {
      url += '/api/movies/genre/' + encodeURIComponent(genre) + '/?page=1&limit=20';
    }

    wx.request({
      url: url,
      method: 'get',
      header: { 'content-type': 'application/json' },
      success: function(res) {
        if (res.data && res.data.success) {
          // Standard API response format: {success, data, meta, error}
          that.setData({ movies: res.data.data });
        } else {
          // Handle error case
          var errorMsg = res.data && res.data.error ? res.data.error : 'Failed to load movies';
          console.error('API error:', errorMsg);
          wx.showToast({ title: errorMsg, icon: 'none' });
          that.setData({ movies: [] });
        }
      },
      fail: function(err) {
        console.error('Failed to load movies:', err);
        wx.showToast({ title: 'Failed to load movies', icon: 'none' });
      }
    });
  },

  // Record recommendation to history
  recordRecommendation: function(movieId, sourceMovieId, modelName) {
    var userId = wx.getStorageSync('user_id');
    if (!userId) {
      console.error('No user_id found in storage');
      return;
    }

    wx.request({
      url: app.globalData.apiBaseUrl + '/api/recommend/record/',
      method: 'post',
      data: {
        user_id: userId,
        movie_id: movieId,
        source_movie_id: sourceMovieId,
        model_name: modelName || 'NCF'
      },
      header: {
        'content-type': 'application/json'
      },
      success: function(res) {
        if (res.data && res.data.success) {
          console.log('Recommendation recorded:', res.data.data);
        } else {
          console.error('Failed to record recommendation:', res.data.error);
        }
      },
      fail: function(err) {
        console.error('Request failed:', err);
      }
    });
  },

  // 推荐同类型电影
  post_st_movies: function (event) {
    var that = this;
    var sourceMovieId = event.currentTarget.dataset.movie_id;

    // 向后端服务器发出请求
    wx.request({
      url: app.globalData.apiBaseUrl + '/post_st_movies/',
      // 发送的数据为电影的ID
      data: {
        movie_id: sourceMovieId,
      },
      // POST方法
      method: 'post',
      header: {
        'content-type': 'application/x-www-form-urlencoded' // 默认值
      },
      // 成功后执行
      success(res) {
        var movieData = res.data.data || res.data;
        // 更新电影信息
        that.setData({
          movies: movieData,
          showModelBadge: true,
          lastSourceMovieId: sourceMovieId
        });
        console.log(that.data.movies[0].movie_id);

        // Record recommendations to history
        if (movieData && typeof movieData === 'object') {
          Object.keys(movieData).forEach(function(key) {
            var movie = movieData[key];
            if (movie && movie.movie_id) {
              that.recordRecommendation(movie.movie_id, sourceMovieId, 'NCF');
            }
          });
        }
      },
      fail: function(err) {
        console.error('Failed to get same-type recommendations:', err);
        wx.showToast({
          title: 'Failed to get recommendations. Please try again.',
          icon: 'none',
          duration: 3000
        });
      }
    })
  },

  // 推荐看过这个电影的人喜欢的电影
  post_of_movies: function (event) {
    var that = this;
    var sourceMovieId = event.currentTarget.dataset.movie_id;

    // 向后端服务器发出请求
    wx.request({
      url: app.globalData.apiBaseUrl + '/post_of_movies/',
      // 发送的数据为电影的ID
      data: {
        movie_id: sourceMovieId,
      },
      // POST方法
      method: 'post',
      header: {
        'content-type': 'application/x-www-form-urlencoded' // 默认值
      },
      // 成功后执行
      success(res) {
        var movieData = res.data.data || res.data;
        // 更新电影信息
        that.setData({
          movies: movieData,
          showModelBadge: true,
          lastSourceMovieId: sourceMovieId
        });
        console.log(that.data.movies[0].movie_id);

        // Record recommendations to history
        if (movieData && typeof movieData === 'object') {
          Object.keys(movieData).forEach(function(key) {
            var movie = movieData[key];
            if (movie && movie.movie_id) {
              that.recordRecommendation(movie.movie_id, sourceMovieId, 'NCF');
            }
          });
        }
      },
      fail: function(err) {
        console.error('Failed to get collaborative recommendations:', err);
        wx.showToast({
          title: 'Failed to get recommendations. Please try again.',
          icon: 'none',
          duration: 3000
        });
      }
    })
  },

  // 电影推荐按钮的逻辑功能
  recommend_movies: function (event) {
    // 如果是0模式
    if (this.data.recommend_mode == 0) {
      this.post_st_movies(event);
    }
    // 如果是1模式
    else if (this.data.recommend_mode == 1) {
      this.post_of_movies(event);
    }
  },

  // 随机获取电影函数逻辑功能
  get_rand_movies: function () {
    var that = this;
    // 向后端服务器发出请求
    wx.request({
      url: app.globalData.apiBaseUrl + '/get_rand_movies/',
      data: {
      },
      // GET方法
      method: 'get',
      header: {
        'content-type': 'application/x-www-form-urlencoded' // 默认值
      },
      // 成功后执行
      success(res) {
        // 更新电影信息
        that.setData({ movies: res.data })
        console.log(that.data.movies[0].movie_id);
      }
    })
  },


  /**
   * 生命周期函数--监听页面加载
   */
  onLoad: function (options) {
    this.loadMoviesByGenre('All');
  },

  /**
   * 生命周期函数--监听页面初次渲染完成
   */
  onReady: function () {

  },

  /**
   * 生命周期函数--监听页面显示
   */
  onShow: function () {

  },

  /**
   * 生命周期函数--监听页面隐藏
   */
  onHide: function () {

  },

  /**
   * 生命周期函数--监听页面卸载
   */
  onUnload: function () {

  },

  /**
   * 页面相关事件处理函数--监听用户下拉动作
   */
  onPullDownRefresh: function () {

  },

  /**
   * 页面上拉触底事件的处理函数
   */
  onReachBottom: function () {

  },

  /**
   * 用户点击右上角分享
   */
  onShareAppMessage: function () {

  }
})
