# 处理微信小程序端的数据请求
import datetime
import json
import re
# 浮点数计算
from decimal import Decimal

# 导入蓝图、响应、重定向、反向解析、g对象等
from flask import Blueprint, request, jsonify, make_response, redirect, url_for, g
# 数据库 或逻辑处理
from sqlalchemy import or_
# 导入所有数据模型
import config.system_config
from web.models.food.food_models import *
# 导入会员表数据模型
# from web.models.wx_food.wx_models import *

# 导入公共方法、设置密码加密，token值、自定义渲染方法、产生随机salt 方法
from utils.utils import gene_pwd, gene_auth_code, ops_render, random_salt
# 导入常量
from config import constants
# 导入数据库操作类
from application import db
# 导入配置项
from config.system_config import Config
from utils.utils import get_wechat_openid
from web.models.wx_food.wx_models import Member, OauthMemberBind, MemberComments, Order, OrderItem

api_bp = Blueprint('api_wx', __name__)

@api_bp.route('/')
@api_bp.route('/index')
def index():
    return "你看到啦"

# 微信登录
@api_bp.route('/member/login', methods=['POST'])
def login():
    resp = {'code': 200, 'msg': '登录成功', 'data': {}}

    req = request.values

    # 验证是否存在code
    js_code = req.get('code','')
    if not js_code or len(js_code) < 1:
        resp['code'] = -1
        resp['msg'] = '缺少小程序登录凭证'
        return jsonify(resp)

    # 获取openid
    openid = get_wechat_openid(js_code)
    if openid is None:
        resp['code'] = -1
        resp['msg'] = '调用微信后台接口出错!'
        return jsonify(resp)

    # 查询当前用户是否存在
    oauth_obj = OauthMemberBind.query.filter_by(openid=openid).first()

    # 如果不存在 则添加用户
    if not oauth_obj:

        nickname = req.get('nickName', '')
        sex = req.get('gender', 0)
        avatar_url = req.get('avatarUrl', '')

        # 获取到用户信息表对象
        member_obj = Member()
        member_obj.nickname = nickname
        member_obj.sex = sex
        member_obj.avatar_url = avatar_url
        member_obj.login_salt = random_salt()

        db.session.add(member_obj)
        db.session.commit()

        # 第三方登录关系表
        bind_obj = OauthMemberBind()
        bind_obj.member_id = member_obj.id
        bind_obj.type = req.get('type', '')
        bind_obj.openid = openid
        db.session.add(bind_obj)
        db.session.commit()

        oauth_obj = bind_obj

    member_obj = Member.query.get(oauth_obj.member_id)

    # 获取授权码token
    _gene_auth_code = gene_auth_code(member_obj,'member')
    if _gene_auth_code is None:
        resp['code'] = -1
        resp['msg'] = '授权码不能为None!'
        return jsonify(resp)


    token = '%s#%s' % (_gene_auth_code, member_obj.id)

    # 设置token值
    resp['data'] = {'token': token}

    return jsonify(resp)

@api_bp.route('/member/check-reg', methods=['POST'])
def check_reg():
    resp = {'code': 200, 'msg': '验证成功', 'data': {}}

    req = request.values

    # 验证是否存在code
    js_code = req.get('code','')
    if not js_code or len(js_code) < 1:
        resp['code'] = -1
        resp['msg'] = '缺少小程序登录凭证'
        return jsonify(resp)

    # 获取openid
    openid = get_wechat_openid(js_code)
    if openid is None:
        resp['code'] = -1
        resp['msg'] = '调用微信后台接口出错!'
        return jsonify(resp)

    # 查询当前用户是否登录过 没有则提示用户授权登录
    oauth_obj = OauthMemberBind.query.filter_by(openid=openid).first()

    if not oauth_obj:
        resp['code'] = -1
        resp['msg'] = '未绑定账号!'
        return jsonify(resp)

    # 根据第三方绑定表的用户id 获取用户信息
    member_obj = Member.query.get(oauth_obj.member_id)
    if not member_obj:
        resp['code'] = -1
        resp['msg'] = '未查询到绑定信息!'
        return jsonify(resp)

    # 获取授权码token
    _gene_auth_code = gene_auth_code(member_obj,'member')
    if _gene_auth_code is None:
        resp['code'] = -1
        resp['msg'] = '授权码不能为None!'
        return jsonify(resp)

    token = '%s#%s' % (_gene_auth_code, member_obj.id)

    print('-------------------------')
    print(token)
    print('-------------------------')

    # 把token值传给小程序端
    resp['data'] = {'token': token}

    return jsonify(resp)

# 食物首页
@api_bp.route('/food/index')
def food_index():
    resp = {'code': 200, 'msg': '请求成功', 'data': {}}

    # 获取食物分类 状态为正常的数据 并且根据权重降序
    cat_list = FoodCat.query.filter_by(status=1).order_by(FoodCat.weight.desc()).all()

    data_cat_list = [{
        'id': 0,
        'name': '全部',
    }]

    if cat_list:
        for item in cat_list:
            tep_data = {
                "id": item.id,
                "name": item.name
            }
            data_cat_list.append(tep_data)

        resp['data']['cat_list'] = data_cat_list

    else:
        resp['code'] = -1
        resp['msg'] = '未查询到分类数据'
        return jsonify(resp)

    # 获取前三张轮播图
    food_banner = Food.query.filter_by(status=1).order_by(Food.total_count.desc()).limit(3).all()

    # 处理数据 只需要id和封面图片地址
    data_food_list = []
    if food_banner:
        for item in food_banner:
            tmp_data = {
                'id': item.id,
                'pic_url': Config.DOMAIN + url_for('static', filename='upload/' + item.main_image)
            }
            data_food_list.append(tmp_data)

        resp['data']['banner_list'] = data_food_list
    else:
        resp['code'] = -1
        resp['msg'] = '未查询到轮播图数据'
        return jsonify(resp)

    # 返回值只能是字符串
    return jsonify(resp)


# 筛选 搜索
@api_bp.route('/food/search')
def food_search():
    resp = {'code': 200, 'msg': '请求成功', 'data': {}}
    req = request.values
    c_id = int(req.get('cat_id', 0))
    page = int(req.get('page', 1))
    size = int(req.get('size', 10))

    if page < 1:
        page = 1

    offset = (page - 1) * size

    query = Food.query.filter_by(status=1)
    if c_id > 0:
        query = query.filter(Food.cat_id == c_id)

    food_list = query.order_by(Food.total_count.desc(), Food.id.desc()).offset(offset).limit(size).all()
    data_food_list = []

    if food_list:
        for item in food_list:
            tmp_data = {
                'id': item.id,
                'name': item.name,
                'price': str(item.price),
                'min_price': str(item.price),
                'tags': str(item.tags),
                'pic_url': Config.DOMAIN + url_for('static', filename='upload/' + item.main_image)
            }

            data_food_list.append(tmp_data)

    resp['data']['list'] = data_food_list

    return jsonify(resp)


# 菜品详情
@api_bp.route('/food/info', methods=['GET'])
def food_info():
    resp = {'code': 200, 'msg': '请求成功', 'data': {}}

    req = request.values
    f_id = req.get('food_id', 0)

    info = Food.query.get(f_id)
    if not info or info.status == 0:
        resp['code'] = -1
        resp['msg'] = '菜品不存在'
        return jsonify(resp)

    resp['data']['info'] = {
        'id': info.id,
        'name': info.name,
        'summary': info.summary,
        'price': info.price,
        'main_image': Config.DOMAIN + url_for('static',filename='upload/' + info.main_image),
        'stock': info.stock,
        'tags': info.tags,
        'total_count': info.total_count,
        'view_count': info.view_count,
        'comment_count': info.comment_count
    }

    return jsonify(resp)

# 获取当前菜品所有评论
@api_bp.route('/comment/list')
def comment_list():
    resp = {'code': 200, 'msg': '操作成功', 'data': {}}
    food_id = request.args.get('food_id')

    if not food_id:
        resp['code'] = -1
        resp['msg'] = '没有这个菜品'
        return jsonify(resp)

    # 执行关联查询
    comments = db.session.query(
        MemberComments.id,
        MemberComments.member_id,
        MemberComments.content,
        MemberComments.score,
        MemberComments.created_at,
        Member.nickname
    ).join(
        Member, Member.id == MemberComments.member_id
    ).filter(
        MemberComments.foods_ids == str(food_id)  # 精确匹配菜品ID
    ).all()

    # 格式化结果
    results = [{
        "id": comment.id,
        "member_id": comment.member_id,
        "nickname": comment.nickname,  # 直接获取昵称
        "content": comment.content,
        "score": comment.score,
        "createTime": comment.created_at.strftime('%Y-%m-%d %H:%M:%S'),  # 格式化时间
        "food_id": food_id  # 返回查询的菜品ID
    } for comment in comments]

    resp['data']['list'] = results
    return jsonify(resp)


# 生成订单的api
@api_bp.route('/order/create', methods=['POST'])
def create_order():
    resp = {'code': 200, 'msg': '订单创建成功', 'data': {}}

    # 1. 获取请求的数据(菜品可能会有多个，是一个[]形式)这里我们使用JSON格式
    data = request.get_json()

    # 是否存在请求的数据
    if not data:
        resp['code'] = -1
        resp['msg'] = '请求的数据为空'
        return jsonify(resp)

    # 2. 获取并且验证token
    auth_header = request.headers.get('Authorization', '')
    token_parts = auth_header.split('#')  # 以#切割返回列表

    if not auth_header or len(token_parts) < 2:
        resp['code'] = -1
        resp['msg'] = '登录失效，请登录~'
        return jsonify(resp)

    try:
        # 3. 验证会员的身份  526ee6832030b08fe629148ba0feaeb8#1
        member_id = int(token_parts[1])
        member = Member.query.get(member_id)
        if not member:
            resp['code'] = -1
            resp['msg'] = '会员信息不存在'
            return jsonify(resp)

        # 4. 提取订单的基本信息
        order_type = data.get('order_type', '堂食')
        table_number = data.get('table_number', '')
        customer_count = int(data.get('customer_count', 1))
        order_notes = data.get('order_notes', '')
        items = data.get('items', [])  # 这里是菜品的数组
        total_amount = Decimal(data.get('total_amount', '0'))
        packagingFee = data.get('packagingFee', '0.00')
        packagingFee = Decimal(packagingFee)

        if not items:
            resp['code'] = -1
            resp['msg'] = '暂时没有找到商品哦~'
            return jsonify(resp)

        # 5. 验证菜品信息，并且计算总金额
        backend_total = Decimal('0.00')
        for item in items:
            dish_id = item.get('dish_id')
            quantity = int(item.get('quantity', 1))

            if not dish_id:
                resp['code'] = -1
                resp['msg'] = '菜品不存在'
                return jsonify(resp)

            food = Food.query.get(dish_id)
            if not food or food.status != 1:
                resp['code'] = -1
                resp['msg'] = f'菜品{dish_id}存在或者下架了~'
                return jsonify(resp)

            if food.stock < quantity:
                resp['code'] = -1
                resp['msg'] = f'菜品{food.name}库存不足~'
                return jsonify(resp)

            # 验证价格
            try:
                item_price = Decimal(str(item.get('price', '0')))

            except:
                item_price = food.price

            if item_price != food.price:
                resp['code'] = -1
                resp['msg'] = f'菜品{food.name}价格不一致~'
                return jsonify(resp)

            backend_total += food.price * quantity

        if order_type == '自取':
            backend_total += packagingFee

        # 检查金额的一致性
        if total_amount != backend_total:
            resp['code'] = -1
            resp['msg'] = f'总金额不一致:前端{total_amount} ===  后台{backend_total}~'
            return jsonify(resp)

        # 6. 创建主订单
        new_order = Order(
            order_type=order_type,
            table_number=table_number,
            customer_count=customer_count,
            order_notes=order_notes,
            total_amount=float(backend_total),
            status='已下单'
        )

        # 7. 生成订单号
        today = datetime.now().strftime("%Y%m%d")
        today_orders = Order.query.filter(
            Order.created_at >= datetime.now().date()
        ).count()
        order_number = f"D{today}-{str(today_orders + 1).zfill(4)}"
        new_order.order_number = order_number

        # 8. 创建订单明细并更新库存
        for item in items:
            dish_id = item.get('dish_id')
            quantity = int(item.get('quantity', 1))
            food = Food.query.get(dish_id)

            order_item = OrderItem(
                dish_id=dish_id,
                dish_name=food.name,
                price=float(food.price),
                quantity=quantity
            )

            new_order.items.append(order_item)

            # 更新食物表库存和销量
            food.stock -= quantity
            food.total_count += quantity

            # 更新菜品销售记录表(FoodSaleChangeLog)
            sale_log = FoodSaleChangeLog(
                food_id=dish_id,
                quantity=quantity,
                price=food.price * quantity,
                member_id=member_id
            )
            db.session.add(sale_log)

            # 更新库存表
            stock_log = FoodStockChangeLog(
                food_id=dish_id,
                unit=-quantity,
                total_stock=food.stock,
                note=f"订单 {order_number}卖出"
            )
            db.session.add(stock_log)

            db.session.add(food)

        # 9. 保存订单
        db.session.add(new_order)
        db.session.commit()

        # 10. 返回响应
        resp['data'] = {
            'order_id': new_order.id,
            'order_number': order_number,
            'total_amount': str(backend_total),
        }


    except Exception as e:
        db.session.rollback()

        # 记录错误日志
        error_content = f"订单创建失败:{str(e)}"
        error_log = ErrorLog(
            content=error_content,
            query_params=str(data)
        )
        db.session.add(error_log)
        db.session.commit()

        resp['code'] = -1
        resp['msg'] = f'订单创建失败:{str(e)}'

    return jsonify(resp)