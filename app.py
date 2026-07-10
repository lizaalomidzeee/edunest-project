from flask import Flask
from ext import db
from routes import main_bp

app = Flask(__name__)
app.secret_key = 'edunest_secure_key_123'


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///edunest.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db.init_app(app)
app.register_blueprint(main_bp)


with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=8000)