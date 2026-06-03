// pages/foodDetail/foodDetail.js
let app = getApp()
Page({

  /**
   * 页面的初始数据
   */
  data: {
    foodDetailsInfo:{}, //菜品详情
    count:1,
    totalPrice:'0.00',
    isFavorite:false
  },

  //默认显示收藏的方法
  collect(){
      //从缓存中获取拥有收藏状态的id数组
      let favDishes = wx.getStorageSync('favDishes') || []
      this.setData({
          isFavorite:favDishes.includes(this.data.foodDetailsInfo.id)
      })
  },

  //收藏的方法
  toggleFavorite(){
    let {foodDetailsInfo,isFavorite} = this.data
    let newStatus = !isFavorite

    //更新本地收藏数据
    let favDishes = wx.getStorageSync('favDishes') || []
    if(newStatus){
        if(!favDishes.includes(foodDetailsInfo.id)){
            favDishes.push(foodDetailsInfo.id)
        }
    }
    else{
        favDishes = favDishes.filter((id)=>{
            return id !== foodDetailsInfo.id
        })
    }

    wx.setStorageSync('favDishes', favDishes)

    this.setData({
        isFavorite:newStatus
    })

    wx.showToast({
      title: newStatus?'已收藏':'已取消收藏',
      icon:'success'
    })
  },

  //实现数量增加的方法
  increaseQuantity(){
      this.setData({
          count:this.data.count+1
      })
      this.calcPrice()
  },
  //实现数量减少的方法
  decreaseQuantity(){
    if(this.data.count>1){
        this.setData({
            count:this.data.count-1
        })
        this.calcPrice()
    }
  },

  //计算当前菜品总价的方法
  calcPrice(){
      let totalPrice = this.data.count * this.data.foodDetailsInfo.price
      this.setData({
          totalPrice:String(totalPrice.toFixed(2))
      })
  },

  addToCart(){
    //   console.log(this.data.count)
    //   console.log(this.data.foodDetailsInfo)
    //   console.log(this.data.cartList)
      //检查购物车中是否存在该菜品
      let cartList = [...this.data.cartList]
      //如果有，拿到当前菜品在cartList数组中的下标值
      let existingItemIndex = cartList.findIndex(item => item.food_id === this.data.foodDetailsInfo.id)
      
      //findIndex方法如果找到了对应的值，返回值为对应的下标
      if (existingItemIndex > -1){
          //更新已有的菜品数量
          cartList[existingItemIndex].count = this.data.count
      }else{
      //如果不是已有的，就新增一个对象
      cartList.push({
          food_id:this.data.foodDetailsInfo.id,
          name:this.data.foodDetailsInfo.name,
          price:this.data.foodDetailsInfo.price,
          pic_url:this.data.foodDetailsInfo.main_image,
          count:this.data.count
      })
      }
  
      //更新购物车数据
      this.setData({
          cartList:cartList
      })

      wx.setStorageSync('cartList', this.data.cartList)

      this.calcPrice()

      //成功提示
      wx.showToast({
        title: '已加入购物车',
        icon:'success'
      })
  },


  /**
   * 生命周期函数--监听页面加载
   */
  onLoad(options) {
      let food_id = options.food_id || ''
      this.getFoodDetails(food_id)

      this.getCommentList(food_id)
  },

  //获取评论数据
  getCommentList(food_id){
    wx.request({
        url: app.buildUrl('/api/comment/list'),
        header:app.getRequestHeader(),
        method:'GET',
        data:{
            food_id:food_id
        },
        success:(res)=>{
            if(res.data.code !== 200){
                app.alert({'content':res.data.msg})
                return
            }
            // console.log(res)
            this.setData({
                reviews:res.data.data.list
            })
            console.log(this.data.reviews)
            console.log(this.data.foodDetailsInfo)
        },
        fail:()=>{
            app.alert({'content':'网络请求失败，请重试'})
        }
      })
  },

  //获取菜品详情的数据
  getFoodDetails(food_id){
    wx.showLoading({
        title: '加载中...',
      })

      wx.request({
        url: app.buildUrl('/api/food/info'),
        header:app.getRequestHeader(),
        method:'GET',
        data:{
            food_id:food_id
        },
        success:(res)=>{
            wx.hideLoading()
            if(res.data.code !== 200){
                app.alert({'content':res.data.msg})
                return
            }

            // console.log(res)
            this.setData({
                foodDetailsInfo:res.data.data.info || {}
            })

            let cartList = wx.getStorageSync('cartList') || []
            let targetItem = cartList.find(item => item.food_id === this.data.foodDetailsInfo.id)
            let num = targetItem ? targetItem.count : 1
            this.setData({
                cartList:cartList,
                count:num
            })

            //确保数据处理完成，计算总价
            this.calcPrice()

            //显示是否已经收藏
            this.collect()
        },

        fail:()=>{
            wx.hideLoading()
            app.alert({'content':'网络请求失败，请重试'})
        }
      })
  },

  /**
   * 生命周期函数--监听页面初次渲染完成
   */
  onReady() {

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