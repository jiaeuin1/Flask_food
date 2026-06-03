from application import app, db
from flask_migrate import Migrate
from web.models.food.food_models import *
from web.models.wx_food.wx_models import *
import www
import sys

migrate = Migrate(app, db)

if __name__ == '__main__':
    try:

        sys.exit(app.run(port=8888, host='0.0.0.0'))
    except Exception as e:
        import traceback

        traceback.print_exc()
