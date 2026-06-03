// pages/login/login.js
let app = getApp() //调用这个全局方法，相当于在这里使用app.js

Page({

  /**
   * 页面的初始数据
   */
  data: {
      remind:true,
      regFlag:false,
      angle:0,
      userInfo:{}
  },

  //登录函数
  login(e){
      if(!e.detail.userInfo){
          wx.showToast({
            title: '登录失败，请重新授权',
            icon:'none'
          })
          return
      }

      //拿到用户信息
      let data = e.detail.userInfo

      //获取用户的code值，用于生成openid
      wx.login({
        success: (res) => {
          if(!res.code){
              wx.showToast({
                title: '登录失败，请重新授权',
                icon:'none'
              })

              return
          }

          data['code'] = res.code
          data['type'] = '微信小程序'

          wx.request({
            // url: 'http://10.56.104.131:8888/api/member/login',
            url:app.buildUrl('/api/member/login'),
            // header:{'content-type':'application/x-www-form-urlencoded'},
            header:app.getRequestHeader(), //如果缓存中有token值就会进行携带
            method:'POST',
            data:data,
            success:(res)=>{
                if(res.data.code !== 200){
                    //展示后台报错信息
                    // console.log(res.data.msg)
                    app.alert({'content':res.data.msg})
                    return
                }
                //如果返回的是200，表示登录成功
                console.log(res)
                //获取token值，并存储
                app.setCache('token',res.data.data.token)
                //调用跳转到点餐首页的方法
                this.goToHome()
            }
          })
        },
      })
  },

  //封装一个跳转到点餐页面的方法
  goToHome(){
    wx.redirectTo({
        url:'/pages/home/home'
    })
  },

  //验证用户是否登录的方法
  checkLogin(){
      wx.login({
        success: (res) => {
          if(!res.code){
              app.alert({'content':'登录失败，请重新授权'})
              return
          }

          wx.request({
            url: app.buildUrl('/api/member/check-reg'),
            header:app.getRequestHeader(), 
            method:'POST',
            data:{code:res.code},
            success:(res)=>{
                if(res.data.code!=200){
                    //显示授权按钮
                    this.setData({
                        regFlag:false
                    })

                    app.alert({'content':res.data.msg})

                    return
                }

                //验证成功，跳转到首页
                app.setCache('token',res.data.data.token)
                // this.goToHome()
                this.setData({
                    regFlag:true
                })
            }
          })
        },
      })
  },

  /**
   * 生命周期函数--监听页面加载
   */
  onLoad(options) {
      this.checkLogin()

      setTimeout(()=>{
        this.setData({
            remind:false
        })
    },2000)
  },

  /**
   * 生命周期函数--监听页面初次渲染完成
   */
  onReady() {
    setTimeout(() => {
      this.setData({
        remind: ''
      })
    }, 1000)

    // 获取加速器的方法，改变css3的z轴切换的值
    // wx.onAccelerometerChange((res) => {
    //   let angle = -(res.x * 30).toFixed(1);
    //   if (angle > 14) {
    //     angle = 14;
    //   } else if (angle < -14) {
    //     angle = -14;
    //   }
    //   if (this.data.angle !== angle) {
    //     this.setData({
    //       angle: angle
    //     });
    //   }
    // });

    let currentAngle = 0;

    wx.onAccelerometerChange((res) => {
    let targetAngle = -(res.x * 30).toFixed(1);
    targetAngle = Math.max(-11, Math.min(11, targetAngle));
    let diff = targetAngle - currentAngle;
    currentAngle += diff * 0.45;
    this.setData({
        angle: currentAngle.toFixed(1)
    });
    });

  },

  /**
   * 生命周期函数--监听页面显示
   */
  onShow() {

  },

  /**
   * 生命周期函数--监听页面隐藏
   */
  onHide() {

  },

  /**
   * 生命周期函数--监听页面卸载
   */
  onUnload() {

  },

  /**
   * 页面相关事件处理函数--监听用户下拉动作
   */
  onPullDownRefresh() {

  },

  /**
   * 页面上拉触底事件的处理函数
   */
  onReachBottom() {

  },

  /**
   * 用户点击右上角分享
   */
  onShareAppMessage() {

  }
})