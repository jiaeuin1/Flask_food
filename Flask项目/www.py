from application import app
from utils.filter import money_format, mobile_format
from web.views.admin import manage_bp
from utils.views import utils_bp
from web.views.api import api_bp

# 进行反向解析的时候，需要加上注册的路由名字
app.register_blueprint(utils_bp, url_prefix='/utils')
app.register_blueprint(manage_bp, url_prefix='/manage')
app.register_blueprint(api_bp, url_prefix='/api')


# 注册过滤器
app.jinja_env.filters['money_format'] = money_format
app.jinja_env.filters['mobile_format'] = mobile_format
