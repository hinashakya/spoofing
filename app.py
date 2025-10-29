from flask import Flask, render_template, redirect, url_for, request, session
from flask_sqlalchemy import SQLAlchemy

# import our model function
from face_recognition_and_liveness.face_liveness_detection.face_recognition_liveness_app import recognition_liveness

app = Flask(__name__)
app.secret_key = 'web_app_for_face_recognition_and_liveness'  # something super secret
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# Database model
class Users(db.Model):
    username = db.Column(db.String(100), primary_key=True)
    name = db.Column(db.String(100))
    password = db.Column(db.String(100))


@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        session.pop('name', None)
        username = request.form['username']
        password = request.form['password']
        user = Users.query.filter_by(username=username).first()
        print(user)

        if user is not None and user.password == password:
            session['name'] = user.name  # store variable in session

            # Run face recognition + liveness
            detected_name, label_name = recognition_liveness(
                'face_recognition_and_liveness/face_liveness_detection/liveness.model.h5',
                'face_recognition_and_liveness/face_liveness_detection/label_encoder.pickle',
                'face_recognition_and_liveness/face_liveness_detection/face_detector',
                'face_recognition_and_liveness/face_recognition/encoded_faces.pickle',
                confidence=0.5
            )

            if user.name == detected_name and label_name == 'real':
                return redirect(url_for('main'))
            else:
                return render_template('login_page.html', invalid_user=True, username=username)
        else:
            return render_template('login_page.html', incorrect=True)

    return render_template('login_page.html')


@app.route('/main', methods=['GET'])
def main():
    name = session['name']
    return render_template('main_page.html', name=name)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        # Preload 4 users into DB
        users_to_add = [
            {"username": "himan_shu", "password": "123456789", "name": "Himanshu"},
            {"username": "hina_s", "password": "123456789", "name": "Hina"},
            {"username": "pal_lavi", "password": "123456789", "name": "Pallavi"},
            {"username": "im_pana", "password": "123456789", "name": "Impana"},
        ]

        for u in users_to_add:
            if not Users.query.filter_by(username=u["username"]).first():
                new_user = Users(username=u["username"], password=u["password"], name=u["name"])
                db.session.add(new_user)

        db.session.commit()

    app.run(debug=True)
