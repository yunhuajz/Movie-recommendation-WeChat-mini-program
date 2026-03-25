//app.js
App({
  onLaunch: function () {
    console.log("app launch")
    // 展示本地存储能力
    var logs = wx.getStorageSync('logs') || []
    logs.unshift(Date.now())
    wx.setStorageSync('logs', logs)

    // Generate or retrieve user_id
    this.generateUserId();

    // 登录
    wx.login({
      success: res => {
      }
    });

    // 获取用户信息
    wx.getSetting({
      success: res => {
        if (res.authSetting['scope.userInfo']) {
          // 已经授权，可以直接调用 getUserInfo 获取头像昵称，不会弹框
          wx.getUserInfo({
            success: res => {
              // 可以将 res 发送给后台解码出 unionId
              this.globalData.userInfo = res.userInfo

              // 由于 getUserInfo 是网络请求，可能会在 Page.onLoad 之后才返回
              // 所以此处加入 callback 以防止这种情况
              if (this.userInfoReadyCallback) {
                this.userInfoReadyCallback(res)
              }
            }
          })
        }
      }
    })
  },

  // Generate UUID v4 format
  generateUUID: function() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
      var r = Math.random() * 16 | 0;
      var v = c == 'x' ? r : (r & 0x3 | 0x8);
      return v.toString(16);
    });
  },

  // Generate or retrieve user_id from storage
  generateUserId: function() {
    var userId = wx.getStorageSync('user_id');
    if (!userId) {
      userId = this.generateUUID();
      wx.setStorageSync('user_id', userId);
      console.log('Generated new user_id:', userId);
    } else {
      console.log('Retrieved existing user_id:', userId);
    }
    this.globalData.userId = userId;
    return userId;
  },

  // Get API base URL based on environment
  getApiBaseUrl: function() {
    // For production: return 'https://your-domain.com/connTest'
    // For development: return 'http://127.0.0.1:8000/connTest'
    // Note: WeChat Mini Program requires HTTPS for production
    const isProd = false; // Set to true for production
    return isProd
      ? 'https://your-domain.com/connTest'
      : 'http://127.0.0.1:8000/connTest';
  },

  globalData: {
    userInfo: null,
    userId: null,
    apiBaseUrl: 'http://127.0.0.1:8080/connTest'
  }
})