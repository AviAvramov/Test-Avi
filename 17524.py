from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# הגדרת חיבור למסד הנתונים (SQLite במקרה הזה)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cameras.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# --- מודל נתונים (SQL Table) ---
class Camera(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    brand = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # Mirrorless, Cinema, DSLR etc.
    price_usd = db.Column(db.Float, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "brand": self.brand,
            "model": self.model,
            "type": self.type,
            "price_usd": self.price_usd
        }


# --- יצירת מסד הנתונים והכנסת נתוני התחלה ---
with app.app_context():
    db.create_all()
    # אם הטבלה ריקה, נוסיף כמה מצלמות לדוגמה
    if not Camera.query.first():
        sample_cameras = [
            Camera(brand='Sony', model='ZV-E10', type='Mirrorless', price_usd=698.00),
            Camera(brand='Canon', model='EOS R5', type='Mirrorless', price_usd=3899.00),
            Camera(brand='Sony', model='FX6', type='Cinema', price_usd=5998.00),
            Camera(brand='Panasonic', model='Lumix GH5', type='Mirrorless', price_usd=1297.00)
        ]
        db.session.bulk_save_objects(sample_cameras)
        db.session.commit()


# --- נקודות קצה (API Endpoints) ---

# 1. קבלת כל המצלמות (GET)
@app.route('/api/cameras', methods=['GET'])
def get_cameras():
    cameras = Camera.query.all()
    return jsonify([camera.to_dict() for camera in cameras]), 200


# 2. קבלת מצלמה ספציפית לפי ID (GET)
@app.route('/api/cameras/<int:camera_id>', methods=['GET'])
def get_camera(camera_id):
    camera = Camera.query.get_or_404(camera_id)
    return jsonify(camera.to_dict()), 200


# 3. הוספת מצלמה חדשה (POST)
@app.route('/api/cameras', methods=['POST'])
def add_camera():
    data = request.get_json()

    # וידוא שכל שדות החובה קיימים
    if not data or not 'brand' in data or not 'model' in data or not 'type' in data:
        return jsonify({"error": "Missing required fields (brand, model, type)"}), 400

    new_camera = Camera(
        brand=data['brand'],
        model=data['model'],
        type=data['type'],
        price_usd=data.get('price_usd')  # שדה אופציונלי
    )
    db.session.add(new_camera)
    db.session.commit()
    return jsonify(new_camera.to_dict()), 201


# 4. מחיקת מצלמה (DELETE)
@app.route('/api/cameras/<int:camera_id>', methods=['DELETE'])
def delete_camera(camera_id):
    camera = Camera.query.get_or_404(camera_id)
    db.session.delete(camera)
    db.session.commit()
    return jsonify({"message": f"Camera {camera_id} deleted successfully"}), 200


if __name__ == '__main__':
    app.run(debug=True)