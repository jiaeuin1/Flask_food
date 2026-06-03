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

manage_bp = Blueprint('manage', __name__)

# 管理登录
@manage_bp.route('/login', methods=['GET', 'POST'])
def login():
    # 如果是get请求，则显示页面
    if request.method == 'GET':
        return ops_render('user/login.html')

    # post请求处理数据，前端页面使用ajax方式请求
    if request.method == 'POST':
        # 准备一个用于返回的字典
        resp = {'code': 200, 'msg': '登录成功', 'data': {}}

        # 获取前端发送的值
        req = request.values
        # 如果没有，则为空字符串
        login_name = req['login_name'] if 'login_name' in req else ''
        login_pwd = req['login_pwd'] if 'login_pwd' in req else ''

        if login_name is None or len(login_name) < 1:
            resp['code'] = -1
            resp['msg'] = '登录用户名不能为空'
            return jsonify(resp)

        if login_pwd is None or len(login_pwd) < 1:
            resp['code'] = -1
            resp['msg'] = '登录密码不能为空'
            return jsonify(resp)

        # print(login_name)
        # print(login_pwd)
        # 根据用户名获取数据
        user_obj = User.query.filter_by(login_name=login_name).first()
        # user_obj = User.query.filter_by(id=1).first()
        # print(user_obj)
        if not user_obj:
            print(1)
            resp['code'] = -1
            resp['msg'] = '请输入正确的用户名和密码'
            return jsonify(resp)

        if user_obj.login_pwd != gene_pwd(login_pwd, user_obj.login_salt):
            print(2)
            resp['code'] = -1
            resp['msg'] = '请输入正确的用户名和密码'
            return jsonify(resp)

        if user_obj.status != 1:
            resp['code'] = -1
            resp['msg'] = '账号已被禁用，请联系管理员处理！'
            return jsonify(resp)

        # 创建一个响应对象,并且将字典转换为json字符串
        response = make_response(json.dumps(resp))

        # 产生授权码给cookie使用
        _gene_auth_code = gene_auth_code(user_obj, 'user')
        if _gene_auth_code is None:
            resp['code'] = -1
            resp['msg'] = 'GeneAuthCode不能为None！'
            return jsonify(resp)

        # 存储cookie，id值。设置过期时间为120天
        response.set_cookie(Config.AUTH_COOKIE_NAME, '%s#%s' % (_gene_auth_code, user_obj.id), 60 * 60 * 24 * 120)

        return response

# 管理首页
@manage_bp.route('/index')
def index():
    return ops_render('index/index.html')

# 退出登录
@manage_bp.route('/logout')
def logout():
    response = make_response(redirect(url_for('manage.login')))
    response.delete_cookie(Config.AUTH_COOKIE_NAME)
    return response

# 账号管理
@manage_bp.route('/account/list')
def account_list():
    # 默认分页起始从第一页开始,没有获取到值，则默认为1
    page = int(request.args.get('page', 1))

    # 操作数据库
    query = User.query

    # 默认状态
    status_name = int(request.args.get('status', -1))

    # 有值就取值
    if status_name > -1:
        query = query.filter(User.status == status_name)

    # 姓名或者手机号验证，默认为空
    mix_kw = request.args.get('mix_kw', '')


    # 搜索分页：
    if mix_kw:
        rule = or_(User.nickname.contains('%s' % mix_kw), User.mobile.contains('%s' % mix_kw))
        page_data = query.filter(rule).order_by(User.id.desc()).paginate(page=page, per_page=Config.PER_PAGE)
    else:
        page_data = query.order_by(User.id.desc()).paginate(page=page, per_page=Config.PER_PAGE)

    resp_data = {
        'list': page_data,
        'status_mapping': constants.STATUS_MAPPING
    }

    return ops_render('account/index.html', resp_data)

# 用户编辑和添加
@manage_bp.route('/account/edit', methods=['GET', 'POST'])
def account_edit():
    # 编辑或者是添加的页面
    if request.method == 'GET':
        u_id = int(request.args.get('id', 0))

        user_obj = None
        if u_id:
            user_obj = User.query.get(u_id)

        resp_data = {'info': user_obj}
        return ops_render('account/set.html', resp_data)

    if request.method == 'POST':
        resp = {'code': 200, 'msg': '修改成功！', 'data': {}}
        req = request.values
        u_id = req['id'] if 'id' in req else 0
        nickname = req['nickname'] if 'nickname' in req else ''
        mobile = req['mobile'] if 'mobile' in req else ''
        email = req['email'] if 'email' in req else ''
        login_name = req['login_name'] if 'login_name' in req else ''
        login_pwd = req['login_pwd'] if 'login_pwd' in req else ''

        if nickname is None or len(nickname) < 2:
            resp['code'] = -1
            resp['msg'] = '请输入符合规范的昵称!'
            return jsonify(resp)

        mobile_pattern = re.compile(r'^(13[0-9]|14[5|7]|15[0|1|2|3|4|5|6|7|8|9]|18[0|1|2|3|5|6|7|8|9])\d{8}$')
        if mobile is None or not mobile_pattern.match(mobile):
            resp['code'] = -1
            resp['msg'] = '请输入有效的手机号！'
            return jsonify(resp)

        if email is None or len(email) < 1:
            resp['code'] = -1
            resp['msg'] = 'Email不能为空!'
            return jsonify(resp)

        email_pattern = re.compile(r'^\w+([-+.]\w+)*@\w+([-.]\w+)*\.\w+([-.]\w+)*$')

        if not email_pattern.match(email):
            resp['code'] = -1
            resp['msg'] = '请输入有效的Email地址！'
            return jsonify(resp)

        if login_name is None or len(login_name) < 2:
            resp['code'] = -1
            resp['msg'] = '请输入符合规范的用户名!'
            return jsonify(resp)

        if login_pwd is None or len(login_pwd) < 6:
            resp['code'] = -1
            resp['msg'] = '请输入符合规范的密码!'
            return jsonify(resp)

        has_user = User.query.filter(User.login_name == login_name, User.id != u_id).first()
        if has_user:
            resp['code'] = -1
            resp['msg'] = '该用户登录名已存在，请更换一个重新注册!'
            return jsonify(resp)

        user_obj = User.query.get(u_id)
        if not user_obj:
            resp['msg'] = '新增成功！'
            user_obj = User()

        # 如果有值，其实是重新赋值
        user_obj.nickname = nickname
        user_obj.mobile = mobile
        user_obj.email = email
        user_obj.login_name = login_name
        login_salt = random_salt()
        user_obj.login_salt = login_salt
        # 需要加密后添加
        user_obj.login_pwd = gene_pwd(login_pwd, login_salt)

        db.session.add(user_obj)
        db.session.commit()
        return jsonify(resp)

# 查看用户详情
@manage_bp.route('/account_info')
def account_info():
    resp_data = {}
    u_id = int(request.args.get('id', 0))
    if u_id < 1:
        return redirect(url_for('manage.account_list'))

    user_obj = User.query.get(u_id)
    if not user_obj:
        return redirect(url_for('manage.account_list'))

    print(user_obj)
    resp_data['info'] = user_obj

    # 获取用户的日志记录
    # 获取日志的条数,count == 0
    access_obj = AccessLog.query.filter_by(uid=u_id).order_by(AccessLog.created_at.desc()).limit(5)

    # 如果没值，则赋值None
    if not access_obj:
        resp_data['access'] = None

    # print(access_obj)
    resp_data['access'] = access_obj

    return ops_render('account/info.html', resp_data)

# 修改用户状态(删除)
@manage_bp.route('/account/ops', methods=['PUT'])
def account_ops():
    resp = {'code': 200, 'msg': '操作成功!', 'data': {}}
    req = request.values

    u_id = req['id'] if 'id' in req else 0
    act = req['act'] if 'act' in req else ''

    if not u_id:
        resp['code'] = -1
        resp['msg'] = '操作失败！'
        return jsonify(resp)

    if act not in ['remove', 'recover']:
        resp['code'] = -1
        resp['msg'] = '操作失败！'
        return jsonify(resp)

    user_obj = User.query.get(u_id)

    if not user_obj:
        resp['code'] = -1
        resp['msg'] = '指定账户不存在！'
        return jsonify(resp)

    # 当前显示的操作图标如果是remove，则修改用户的状态为 0禁用
    # 当前显示的操作图标如果是recover，则修改用户的状态为 1 恢复正常
    if act == 'remove':
        user_obj.status = 0
    elif act == 'recover':
        user_obj.status = 1

    db.session.commit()
    return jsonify(resp)

# 分类列表
@manage_bp.route('/food/cat/list')
def food_cat_list():
    page = int(request.args.get('page', 1))
    query = FoodCat.query

    status_name = int(request.args.get('status', '-1'))
    if status_name > -1:
        query = query.filter(FoodCat.status == status_name)

    # -号降序排序 先按权重降序，权重相同时按ID降序
    page_data = query.order_by(-FoodCat.weight, -FoodCat.id).paginate(page=page, per_page=Config.PER_PAGE)

    resp_data = {
        'list': page_data,
        'status_mapping': constants.STATUS_MAPPING,
        'current': 'cat'
    }

    return ops_render('food/cat.html', resp_data)

# 分类的编辑和添加
@manage_bp.route('/food/cat/edit', methods=['GET', 'POST'])
def food_cat_edit():
    if request.method == 'GET':
        resp_data = {}
        req = request.args
        c_id = int(req.get('id', 0))

        info = None
        if c_id:
            info = FoodCat.query.get(c_id)

        resp_data['info'] = info

        # resp_data['info'] = info

        return ops_render('food/cat_set.html', resp_data)

    if request.method == 'POST':
        resp = {'code': 200, 'msg': '操作成功！', 'data': {}}
        req = request.values

        # 是否有id传递
        c_id = req['id'] if 'id' in req else 0
        # 有值则拿值，没有为空
        name = req['name'] if 'name' in req else ''
        # 权重默认值为1
        weight = int(req['weight']) if ('weight' in req and int(req['weight']) > 0) else 1

        if not name or len(name) < 1:
            resp['code'] = -1
            resp['msg'] = '类别名称不能为空！'
            return jsonify(resp)

        # 如果c_id有值则证明需要做编辑操作
        info = FoodCat.query.get(c_id)

        # info获取不到，则直接创建一个模型对象
        if not info:
            info = FoodCat()

        info.name = name
        info.weight = weight
        db.session.add(info)
        db.session.commit()
        return jsonify(resp)

# 分类的删除（修改）
@manage_bp.route('/food/cat/ops', methods=['PUT'])
def food_cat_ops():
    resp = {'code': 200, 'msg': '操作成功！', 'data': {}}
    req = request.values

    c_id = req['id'] if 'id' in req else 0
    act = req['act'] if 'act' in req else ''

    if not c_id:
        resp['code'] = -1
        resp['msg'] = '操作失败！'
        return jsonify(resp)

    if act not in ['remove', 'recover']:
        resp['code'] = -1
        resp['msg'] = '操作失败！'
        return jsonify(resp)

    # 获取分类的数据
    cat_obj = FoodCat.query.get(c_id)
    if not cat_obj:
        resp['code'] = -1
        resp['msg'] = '指定的类别不存在'
        return jsonify(resp)

    if act == 'remove':
        cat_obj.status = 0
    elif act == 'recover':
        cat_obj.status = 1

    db.session.commit()

    return jsonify(resp)

# 菜品管理
@manage_bp.route('/food/list')
def food_list():
    resp_data = {'code': 200, 'msg': '获取成功!', 'data': {}}

    page = int(request.args.get('page', 1))  # 如果没有传值，默认为1

    # 简化sql操作
    query = Food.query

    # 接收可用状态
    status_name = int(request.args.get('status', '-1'))

    # 大于-1证明传递了数据库过来
    if status_name > -1:
        query = query.filter(Food.status == status_name)

    # 是否有分类id过来
    cat_id = int(request.args.get('cat_id', 0))
    if cat_id > 0:
        query = query.filter_by(cat_id=cat_id)

    mix_kw = request.args.get('mix_kw', '')
    if mix_kw:
        # 如果有值则需要处理模糊搜索
        rule = or_(Food.name.contains('%s' % mix_kw), Food.tags.contains('%s' % mix_kw))
        page_data = query.filter(rule).order_by(Food.id.desc()).paginate(page=page, per_page=Config.PER_PAGE)
    else:
        # 没有值，则简单分页即可
        # 根据id进行排序，调用paginate分页方法，设置从第1页开始，每页2(条数从配置文件中读取)条数据
        # paginate调用这个方法后，会自动添加一些属性，items属性用于存储当前页的数据
        page_data = query.order_by(Food.id.desc()).paginate(page=page, per_page=Config.PER_PAGE)

    # data = Food.query.all()  ## 从数据库中获取所有的菜品数据,没有做分页的时候

    food_list_obj = FoodCat.query.all()  # 从数据库中获取分类数据

    # resp_data['data'] = data  # 所有的菜品数据,没有做分页的时候，可以这样使用
    resp_data['list'] = page_data  # 分页数据
    resp_data['status_mapping'] = constants.STATUS_MAPPING  # 获取状态
    resp_data['cat_list'] = food_list_obj  # 分类数据
    return ops_render('food/index.html', resp_data)

# 菜品编辑(添加)
@manage_bp.route('/food/edit', methods=['GET', 'POST'])
def food_edit():
    resp = {'code': 200, 'msg': '操作成功~', 'data': {}}

    if request.method == 'GET':
        resp_data = {}

        req = request.args
        f_id = int(req.get('id', 0))

        food_obj = None
        if f_id:
            food_obj = Food.query.get(f_id)

        cat_list = FoodCat.query.all()  # 获取所有的分类
        # resp_data['info'] = None
        resp_data['cat_list'] = cat_list
        resp_data['info'] = food_obj
        return ops_render('food/set.html', resp_data)

    if request.method == 'POST':
        req = request.values

        f_id = req['food_id'] if 'food_id' in req else 0
        c_id = int(req['cat_id']) if 'cat_id' in req else 0
        name = req['name'] if 'name' in req else ''
        price = req['price'] if 'price' in req else ''
        main_image = req['main_image'] if 'main_image' in req else ''
        summary = req['summary'] if 'summary' in req else ''
        stock = int(req['stock']) if 'stock' in req else ''
        tags = req['tags'] if 'tags' in req else ''

        price = Decimal(price).quantize(Decimal('0.00'))

        if c_id < 1:
            resp['code'] = -1
            resp['msg'] = '请选择分类'
            return jsonify(resp)

        if len(name) < 1 or name is None:
            resp['code'] = -1
            resp['msg'] = '名称不符合规范'
            return jsonify(resp)

        if price < 0 or price is None:
            resp['code'] = -1
            resp['msg'] = '售卖价格不能为空且大于等于0'
            return jsonify(resp)

        if main_image is None or len(main_image) < 3:
            resp['code'] = -1
            resp['msg'] = '请上传封面图'
            return jsonify(resp)

        if summary is None or len(summary) < 10:
            resp['code'] = -1
            resp['msg'] = '详情不能少于十个字符！'
            return jsonify(resp)

        if stock < 1:
            resp['code'] = -1
            resp['msg'] = '库存不能小于1'
            return jsonify(resp)

        if tags is None or len(tags) < 1:
            resp['code'] = -1
            resp['msg'] = '请输入标签！'
            return jsonify(resp)

        food_obj = Food.query.get(f_id)
        before_stock = 0  # 为了做库存记录的变更

        if not food_obj:
            food_obj = Food()
        else:
            # 如果有值，获取得到当前库存记录
            before_stock = food_obj.stock

        # 添加或者编辑的操作
        food_obj.cat_id = c_id
        food_obj.name = name
        food_obj.price = price
        food_obj.main_image = main_image
        food_obj.summary = summary
        food_obj.stock = stock
        food_obj.tags = tags

        db.session.add(food_obj)
        db.session.commit()

        # 库存记录变更表的操作
        stock_change = FoodStockChangeLog()

        stock_change.food_id = food_obj.id  # 获取菜品id
        stock_change.unit = int(stock) - int(before_stock)  # 用当前更改的值-之前的值 = 变更了多少的值
        stock_change.total_stock = stock  # 变更值
        stock_change.note = '后台调整'  # 备注
        db.session.add(stock_change)
        db.session.commit()

        return jsonify(resp)

# 菜品的详情
@manage_bp.route('/food/info', methods=['GET'])
def food_info():
    resp_data = {'code': 200, 'msg': '获取成功!', 'data': {}}

    # 基本操作
    # 1. 获取传递过来的id
    # f_id = request.args.get('id')
    # 2. 通过id获取数据库中的内容
    # food_obj = Food.query.get(f_id)
    # resp_data['info'] = food_obj
    # 3. 发送到html页面中
    # return ops_render('food/info.html', resp_data)
    # 4. 在页面中进行渲染

    req = request.args
    f_id = int(req.get('id', 0))
    if f_id < 1:
        return redirect('manage.food_list')

    food_obj = Food.query.get(f_id)
    if not food_obj:
        return redirect('manage.food_list')

    # 关联查询
    stock_change_list = FoodStockChangeLog.query.filter(FoodStockChangeLog.food_id == f_id).order_by(
        FoodStockChangeLog.id.desc()).all()

    resp_data['info'] = food_obj
    resp_data['stock_change_list'] = stock_change_list

    return ops_render('food/info.html', resp_data)

# 菜品的删除（状态修改）
@manage_bp.route('/food/ops', methods=['PUT'])
def food_ops():
    resp = {'code': 200, 'msg': '操作成功!', 'data': {}}
    req = request.values

    f_id = req['id'] if 'id' in req else 0
    act = req['act'] if 'act' in req else ''

    if not f_id:
        resp['code'] = -1
        resp['msg'] = '操作失败！'
        return jsonify(resp)

    if act not in ['remove', 'recover']:
        resp['code'] = -1
        resp['msg'] = '操作失败！'
        return jsonify(resp)

    food_obj = Food.query.get(f_id)
    if not food_obj:
        resp['code'] = -1
        resp['msg'] = '指定的食物不存在！'
        return jsonify(resp)

    if act == 'remove':
        food_obj.status = 0
    elif act == 'recover':
        food_obj.status = 1

    db.session.commit()
    return jsonify(resp)

# 会员管理
@manage_bp.route('/member_list')
def member_list():

    return ops_render('member/index.html')

# 财务管理
@manage_bp.route('/finance_list')
def finance_list():
    return 'ok'

# 统计管理
@manage_bp.route('/stat_list')
def stat_list():
    return 'ok'

# 用户编辑
@manage_bp.route('/user_edit')
def user_edit():
    return 'ok'

# 修改密码
@manage_bp.route('/user_reset_pwd')
def user_reset_pwd():
    return 'ok'


@manage_bp.route('/chart/dashboard')
def chart_dashboard():
    return jsonify({
        "data": {
            "categories": ["1日", "2日", "3日", "4日", "5日", "6日", "7日"],
            "series": [
                {
                    "name": "会员数",
                    "data": [45, 52, 60, 58, 70, 65, 77]  # 今日新增77，近30日趋势用7天模拟
                },
                {
                    "name": "订单数",
                    "data": [120, 135, 142, 138, 150, 145, 160]  # 近30日29383，用7天趋势模拟
                }
            ]
        }
    })

@manage_bp.route('/chart/finance')
def chart_finance():
    return jsonify({
        "data": {
            "categories": ["1日", "2日", "3日", "4日", "5日", "6日", "7日"],
            "series": [
                {
                    "name": "营收",
                    "data": [800, 920, 1005, 980, 1050, 1020, 1100]  # 今日1005，近30日31177，用7天趋势模拟
                },
                {
                    "name": "分享数",
                    "data": [1000, 1100, 1200, 1150, 1250, 1230, 1300]  # 今日1250，近30日45980，用7天趋势模拟
                }
            ]
        }
    })