import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Configure the database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///tourism.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    from models import User, Employee
    # Try to load as regular user first
    user = User.query.get(int(user_id))
    if user:
        return user
    # If not found, try employee
    return Employee.query.get(int(user_id))

with app.app_context():
    # Import models to ensure tables are created
    import models
    db.create_all()
    
    # Create default admin employee if none exists
    from models import Employee, Tour
    from werkzeug.security import generate_password_hash
    
    if not Employee.query.filter_by(username='admin').first():
        admin = Employee(
            username='admin',
            email='admin@tourism.com',
            password_hash=generate_password_hash('admin123'),
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        logging.info("Default admin employee created: admin/admin123")
    
    # Create sample tours if none exist
    if not Tour.query.first():
        tours_data = [
            {
                'name': 'Malecón del rio',
                'description': 'Explora paisajes montanosos espectaculares con senderismo, escalada y vistas panoramicas unicas.',
                'price': 45.000,
                'duration_days': 1,
                'plan_required': 'basic',
                'route_image_url': 'https://agendacolombia.com/wp-content/uploads/2021/08/barranquilla-letrero.jpg',
                'max_capacity': 15
            },
            {
                'name': 'Puerto mocho',
                'description': 'Relajate en playas paradisiacas con aguas cristalinas, deportes acuaticos y experiencias gastronomicas locales.',
                'price': 68.000,
                'duration_days': 2,
                'plan_required': 'basic',
                'route_image_url': 'https://images.unsplash.com/photo-1539650116574-75c0c6d73f6e?w=800',
                'max_capacity': 20
            },
            {
                'name': 'Casa del carnaval',
                'description': 'Experimenta la historia de manera exclusiva con acceso VIP a sitios arqueologicos y tours privados.',
                'price': 120.000,
                'duration_days': 1,
                'plan_required': 'premium',
                'route_image_url': 'https://images.unsplash.com/photo-1539650116574-75c0c6d73f6e?w=800',
                'max_capacity': 8
            },
            {
                'name': 'Estadio Metropolitano',
                'description': 'Vive la experiencia unica de un safari autentico observando la vida salvaje en su habitat natural.',
                'price': 95.000,
                'duration_days': 1,
                'plan_required': 'basic',
                'route_image_url': 'https://images.unsplash.com/photo-1516426122078-c23e76319801?w=800',
                'max_capacity': 12
            },
            {
                'name': 'La ventana del mundo',
                'description': 'Contempla el espectaculo mas impresionante de la naturaleza en los cielos nordicos durante el invierno.',
                'price': 75.000,
                'duration_days': 1,
                'plan_required': 'basic',
                'route_image_url': 'https://images.unsplash.com/photo-1531306728370-e2ebd9d7bb99?w=800',
                'max_capacity': 10
            },
            {
                'name': 'Crucero malecón del Rio VIP',
                'description': 'Navega por el Mediterraneo en un crucero de lujo con suite exclusiva y servicios VIP personalizados.',
                'price': 210.000,
                'duration_days': 1,
                'plan_required': 'premium',
                'route_image_url': 'https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=800',
                'max_capacity': 6
            }
        ]
        
        for tour_data in tours_data:
            tour = Tour(**tour_data)
            db.session.add(tour)
        
        db.session.commit()
        logging.info("Sample tours created")

# Import routes
from routes import *

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
