import datetime
import os


class Config:
    AUTH_COOKIE_NAME = "lgsp_food"

    # 设置全局session失效时间
    PERMANENT_SESSION_LIFETIME = datetime.timedelta(days=30)

    # 项目根路径
    BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    # 静态文件夹路径
    STATIC_DIR = os.path.join(BASE_DIR, 'static')
    # 模板文件夹路径
    TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')

    # 域名
    DOMAIN = 'http://10.56.104.131:8888'

    # 文件上传配置
    UPLOAD = {
        'ext': ['jpg', 'gif', 'bmp', 'jpeg', 'png'],
        'prefix_path': 'web/static/upload/',
        'prefix_url': 'static/upload/'
    }

    # 分页数据量
    PER_PAGE = 4

    # 不需验证的url
    IGNORE_URLS = [
        '^/manage/login',
        '^/api'
    ]
    IGNORE_CHECK_LOGIN_URLS = [
        '^/static',
        '^/favicon.ico',
    ]

    API_IGNORE_URLS = [
        '^/api'
    ]

    # 微信小程序配置
    WX_APPID = 'wx795ba5c1ec6c8fcf'
    WX_SECRET = '7a7c3f478568a851bb64d923e07e038f'