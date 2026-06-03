// pages/home/home.js
let app = getApp()

Page({

  /**
   * 页面的初始数据
   */
  data: {
      banner_list:[], //轮播图数据
      cat_list:[], //分类数据
      currentCategoryId:0, //当前选中分类的ID
      foodList:[], //菜品列表
      page:1, //默认分页
      size:10, //每页数据
      cartList:[], //购物车列表
      totalCount:0, //购物车总数量
      totalPrice:0, //购物车总价格
      showCountPicker: false, // 是否显示数量选择弹窗
      currentFood: {},       // 当前选中的菜品
      count: 1,              // 当前选择的数量
  },

  //跳转到结算页面的方法
  goToCheckout(){
      //判断购物车中是否存在菜品
      if(this.data.totalCount <= 0){
          wx.showToast({
            title: '请先选择菜品',
            icon: 'none'
          })

          return
      }


      //保存购物车数据到本地存储
      const cartInfo = {
          cartList:this.data.cartList,
          totalPrice:this.data.totalPrice
      }

      wx.setStorageSync('cart_info', cartInfo)

      //跳转到结算页面
      wx.navigateTo({
        url: '/pages/checkout/checkout',
      })

      //关闭购物车详情
      this.setData({
          showCartDetail:false
      })
  },

  //获取分类数据的方法
  getData(){
      wx.request({
        url: app.buildUrl('/api/food/index'),
        header:app.getRequestHeader(),
        method:'GET',
        success:(res)=>{
            if(res.data.code!=200){
                //请求失败，展示后台报错信息
                app.alert({'content':res.data.msg})
                return
            }
            let banner_list = res.data.data.banner_list
            let cat_list = res.data.data.cat_list
            this.setData({
                banner_list:banner_list,
                cat_list:cat_list
            })

            // console.log(res)

            //存在分类数据，自动选中第一个分类并加载对应的菜品
            this.setData({
                currentCategoryId:cat_list[0].id
            })
            //获取默认数据
            this.getFoodList(cat_list[0].id)

        }
      })
  },

  //点击分类的处理事件
  onCategoryTap(e){
    //   console.log(e.currentTarget.dataset.id)
    let currentCategoryId = e.currentTarget.dataset.id
    if (currentCategoryId !== this.data.currentCategoryId){
        this.setData({
            currentCategoryId:currentCategoryId
        })

        this.getFoodList(currentCategoryId)
    }
  },

  //获取指定分类的菜品列表
  getFoodList(categoryId){
      wx.showLoading({
        title: '加载中...',
      })

      wx.request({
        url: app.buildUrl('/api/food/search'),
        header:app.getRequestHeader(),
        method:'GET',
        data:{
            cat_id:categoryId,
            page:this.data.page,
            size:this.data.size,
        },
        success:(res)=>{
            wx.hideLoading()
            if(res.data.code !== 200){
                app.alert({'content':res.data.msg})
                return
            }

            //分页的逻辑：先将旧的数据取出和新的数据拼接成一个新的数组，再将新数组赋值给foodList

            this.setData({
                foodList:res.data.data.list || []
            })
            // console.log(res)
        },

        fail:()=>{
            wx.hideLoading()
            app.alert({'content':'网络请求失败，请重试'})
        }
      })
  },

  //显示数量弹窗的方法
  showCountPicker(e){
      //获取传递过来的id值
      let foodId = e.currentTarget.dataset.foodId
      //console.log(e)

      //获取得到当前点击的菜品信息
      //find() 过滤得到满足条件的元素
      let food = this.data.foodList.find((item)=>{return item.id === foodId})
      //let food = this.data.foodList.find(item=>item.id === foodId)

      if(food){
          //显示数量选择弹窗

          // 检查购物车中是否已经存在这个菜品
          let cartItem = this.data.cartList.find(item => item.food_id === foodId)

        //   console.log(cartItem)

          this.setData({
            showCountPicker: true,
            currentFood: food,
            count: cartItem ? cartItem.count : 1
        })
      }

  },

  //隐藏数量选择的弹窗方法
  hideCountPicker(){
      this.setData({
          showCountPicker:false,
          count:1 //初始化数量为1
      })
  },

  //数量增加的方法
  increaseCount(){
      this.setData({
          count:this.data.count+1
      })
  },

  //数量减少的方法
  decreaseCount(){
      if(this.data.count>1){
          this.setData({
              count:this.data.count-1
          })
      }
  },
  
  //确认添加到购物车
  confirmAddToCart(){
      let food = this.data.currentFood
      let count = this.data.count
      let {id,name,price,pic_url} = food

      //检查购物车中是否存在该菜品
      let cartList = [...this.data.cartList]
      //如果有，拿到当前菜品在cartList数组中的下标值
      let existingItemIndex = cartList.findIndex(item => item.food_id === food.id)

      //findIndex方法如果找到了对应的值，返回值为对应的下标
      if (existingItemIndex > -1){
          //更新已有的菜品数量
          cartList[existingItemIndex].count = count
      }else{
        //如果不是已有的，就新增一个对象
        cartList.push({
            food_id:id,
            name:name,
            price:price,
            pic_url:pic_url,
            count:count
        })
      }

      //更新购物车数据
      this.setData({
          cartList:cartList
      })

    //   console.log(cartList)

      //隐藏弹窗
      this.hideCountPicker()

      //计算总价和总数量的方法
      this.calculateTotal()

      //成功提示
      wx.showToast({
        title: '已加入购物车',
        icon:'success'
      })

  },

  //计算购物车总价和总数量的方法
  calculateTotal(){
      let totalPrice = 0
      let totalCount = 0

    //   console.log(this.data.cartList)
      this.data.cartList.forEach((item)=>{
          totalPrice += item.price * item.count
          totalCount += item.count
        })

      this.setData({
          totalPrice:totalPrice.toFixed(2),
          totalCount:totalCount
      })
  },

  //显示购物车详情的方法
  showCartDetail(){
      if(this.data.cartList.length>0){
        this.setData({
            showCartDetail:true
        })
      }else{
          wx.showToast({
            title: '购物车是空的，快去点餐吧',
            icon:'none'
          })
      }

    //   this.setData({
    //       showCartDetail:true
    //   })
  },

  //隐藏购物车详情的方法
  hideCartDetail(){
      this.setData({
          showCartDetail:false
      })
  },

  //增加购物车详情中的菜品数量
  increaseCartItem(e){
      let foodId = e.currentTarget.dataset.foodId
      let cartList = [...this.data.cartList]
      let index = cartList.findIndex(item=>{return item.food_id === foodId})

      if(index > -1){
          cartList[index].count += 1
          this.setData({
              cartList:cartList
          })

          //重新计算总条数和总价
          this.calculateTotal()
      }
  },

  //减少购物车详情中的菜品数量
  decreaseCartItem(e){
    let foodId = e.currentTarget.dataset.foodId
    let cartList = [...this.data.cartList]
    let index = cartList.findIndex(item=>{return item.food_id === foodId})

    if(index > -1 && cartList[index].count > 1 ){
        cartList[index].count -= 1
        this.setData({
            cartList:cartList
        })

        //重新计算总条数和总价
        this.calculateTotal()
    }
  },

  //清空购物车
  clearCart(){
      wx.showModal({
        title: '温馨提示',
        content: '确定要清空购物车吗',
        complete: (res) => {      
          if (res.confirm) {
            //数据初始化
            this.setData({
                cartList:[],
                totalPrice:0.00,
                totalCount:0
            })
            //关闭购物车详情
            this.hideCartDetail()
          }
        }
      })
  },

  goToFoodDetail(e){
    //   console.log('进来了')
      let foodId = e.currentTarget.dataset.foodId
      wx.navigateTo({
        url: `/pages/foodDetail/foodDetail?food_id=${foodId}`,
      })
  },

  /**
   * 生命周期函数--监听页面加载
   */
  onLoad(options) {
      this.getData()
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
      //从本地存储加载购物车数据，如果取不到值，则为空数组
      let cartList = wx.getStorageSync('cartList') || []

      //赋值
      this.setData({cartList:cartList})

      //计算总价和总条数
      if(cartList.length > 0){
        this.calculateTotal()
      }else{this.setData({
          totalCount:0,
          totalPrice:0
      })}
  },

  /**
   * 生命周期函数--监听页面隐藏
   */
  onHide() {
      //保存购物车数据到本地存储
      wx.setStorageSync('cartList', this.data.cartList)
  },

  /**
   * 生命周期函数--监听页面卸载
   */
  onUnload() {
    wx.setStorageSync('cartList', this.data.cartList)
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