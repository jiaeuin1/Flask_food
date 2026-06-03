import json
import os
import re
from flask import Blueprint, request, current_app, redirect, url_for, g, jsonify
from utils.utils import add_access_log, upload_image, check_login, list_image, upload_file
from config.system_config import Config

utils_bp = Blueprint('utils', __name__)


# 钩子函数,检查是否登录账号，用于验证后台管理
@utils_bp.before_app_request
def before_request():
    # 未登录拦截

    # 获取不需要拦截的路由地址
    ignore_urls = Config.IGNORE_URLS
    ignore_check_login_urls = Config.IGNORE_CHECK_LOGIN_URLS
    path = request.path

    # print(ignore_check_login_urls)
    # 创建正则对象，验证匹配是否需要拦截
    pattern = re.compile('%s' % '|'.join(ignore_check_login_urls))

    # 如果是进入的静态资源，后续不再处理
    if pattern.match(path):
        return

    # 验证登录状态，并获取用户数据对象
    user_obj = check_login()

    # 有值，存储到g对象中，方便后续调用
    g.current_user = None
    if user_obj:
        g.current_user = user_obj


    # 加入访问日志
    add_access_log()

    # 验证是否为登录页面，如果是则后续不处理
    pattern = re.compile('%s' % '|'.join(ignore_urls))
    if pattern.match(path):
        return

    # 进入其他页面，如果没有登录，则重定向到登录页面
    if not user_obj:
        return redirect(url_for('manage.login'))

    return


# 富文本图片上传
@utils_bp.route('/ueditor/upload', methods=['GET', 'POST'])
def ueditor_upload():
    req = request.values
    action = req['action'] if 'action' in req else ''

    if action == 'config':
        with open(os.path.join(current_app.static_folder, 'plugins', 'ueditor', 'upload_config.json')) as fp:
            try:
                config_data = json.loads(re.sub(r'\/\*.*\*\/', '', fp.read()))
            except:
                config_data = {}
        return jsonify(config_data)

    if action == 'uploadimage':
        return upload_image()

    if action == 'listimage':
        return list_image()

    return 'upload'


# 图片上传
@utils_bp.route('/upload_pic', methods=['GET', 'POST'])
def upload_pic():
    file_target = request.files
    upfile = file_target['upfile'] if 'upfile' in file_target else None

    callback_target = 'window.parent'

    if upfile is None:
        return '<script>{0}.error("{1}")</script>'.format(callback_target, '上传失败')

    ret = upload_file(upfile)
    if ret['code'] != 200:
        return '<script>{0}.error("{1}")</script>'.format(callback_target, '上传失败:' + ret['msg'])

    return '<script>{0}.success("{1}")</script>'.format(callback_target, ret['data']['file_key'])
