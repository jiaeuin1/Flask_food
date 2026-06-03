// pages/checkout/checkout.js
let app = getApp()
Page({

  /**
   * 页面的初始数据
   */
  data: {
    cartList: [],          // 购物车列表
    totalPrice: '0.00',    // 购物车总价
    productTotal: '0.00',  // 商品金额（不含打包费）
    totalCount: 0,         // 购物车总数量
    remark: '',            // 订单备注
    packagingFee: '2.00',  // 打包费用
    diningMethod: 'dine_in', // 用餐方式：dine_in-堂食，takeout-到店自取
    tableNumber: '',       // 桌号/取餐号
    customerCount: 1,      // 用餐人数
    submitLoading: false   // 提交订单按钮加载状态
  },

  /**
   * 生命周期函数--监听页面加载
   */
  onLoad(options) {
    // 从本地存储加载购物车数据
    const cartList = wx.getStorageSync('cartList') || [];
    this.setData({
      cartList: cartList
    });
    
    // 计算总价和总数量
    this.calculateTotal();
  },

  // 计算总价和总数量的方法
  calculateTotal(){
    let totalPrice = 0
    let totalCount = 0

  //   console.log(this.data.cartList)
    this.data.cartList.forEach((item)=>{
        totalPrice += item.price * item.count
        totalCount += item.count
      })

    // 如果选择自取 加上打包费
    if(this.data.diningMethod=='takeout'){
        totalPrice += parseFloat(this.data.packagingFee)
    }

    this.setData({
        totalPrice:totalPrice.toFixed(2),
        totalCount:totalCount,
        productTotal:(totalPrice - (this.data.diningMethod == 'takeout'?parseFloat(this.data.packagingFee):0)).toFixed(2)
      })
    },


  // 选择用餐方式
  selectDiningMethod(e){
      const method = e.currentTarget.dataset.method
      console.log(e)
      this.setData({
          diningMethod:method
      })

      this.calculateTotal()
  },

  // 获取取餐号
  inputTableNumber(e){
    //   console.log(e)
    this.setData({
        tableNumber:e.detail.value
    })
  },

  // 用餐人数
  inputCustomerCount(e){
      this.setData({
          customerCount:e.detail.value
      })
  },

  decreaseCustomerCount(){
      if(this.data.customerCount>1){
        this.setData({
            customerCount:this.data.customerCount-1
        })
      }
  },

  increaseCustomerCount(){
    this.setData({
        customerCount:this.data.customerCount+1
    })
  },

  // 订单备注
  inputRemark(e){
      this.setData({
          remark:e.detail.value
      })
  },

  // 提交订单
  submitOrder(){
      // 验证购物车是否有值
      if(this.data.cartList.length === 0){
          wx.showToast({
            title: '购物车空空如也~',
            icon: 'none'
          })

          return
      }

      // 验证桌号 取餐号
      if(!this.data.tableNumber){
          wx.showToast({
            title: `请填写${this.data.diningMethod == 'dine_in'?'桌号':'取餐号'}`,
            icon: 'none'
          })

          return
      }

      // 设置按钮加载状态
      this.setData({
          submitLoading:true
      })

      // 构建订单数据
      let {diningMethod,tableNumber,customerCount,remark,totalPrice,cartList,packagingFee} = this.data

      const orderData = {
        order_type:diningMethod == 'dine_in'?'堂食':'自取',
        table_number:tableNumber,
        customer_count:customerCount,
        order_notes:remark,
        total_amount:totalPrice,
        packagingFee:packagingFee,

        // 订单商品
        items:cartList.map(item=>{
            return {
                dish_id:item.food_id,
                dish_name:item.name,
                price:item.price,
                quantity:item.count
            }
        })
      } 

      // 发送订单数据到服务器
      wx.request({
        url: app.buildUrl('/api/order/create'),
        header: app.getArrayRequestHeader(),
        method: 'POST',
        data: JSON.stringify(orderData),
        success: res => {
          this.setData({
            submitLoading:false
          })
  
          if (res.data.code !== 200) {
            // 请求失败，展示后台报错信息
            app.alert({
              'content': res.data.msg
            })
            return
          }
  
          // 清空购物车
          wx.setStorageSync('cartList', [])
  
          // 显示成功提示
          wx.showToast({
            title: '订单提交成功',
            icon:'success'
          })
  
          // 如果有订单详情页，可以进行跳转
          setTimeout(()=>{
            // 返回上一页
            wx.navigateBack()
          },1500)
  
        },
        fail: () => {
          app.alert({
            'content': '网络请求失败，请重试'
          })
          setTimeout(()=>{
            // 返回上一页
            wx.navigateBack()
          },1500)
  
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