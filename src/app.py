from flask import Flask, request, redirect, url_for, render_template, session, flash
from flask_mysqldb import MySQL
from werkzeug.security import check_password_hash, generate_password_hash
from flask_jwt_extended import create_access_token, JWTManager
from dotenv import load_dotenv
import os, random, requests

url = 'https://futuramaapi.com/api/characters'
########### BLOQUE PETICIÓN ############
def get_dats():
    peticion = requests.get(url)
    datos = peticion.json()

    return datos['items']

########### FIN BLOQUE PETICIÓN ############


load_dotenv()
app = Flask(__name__)

########### BLOQUE CREDENCIALES ############
app.config['MYSQL_USER'] = os.environ.get('MYSQL_USER')
app.config['MYSQL_PASSWORD'] = os.environ.get('MYSQL_PASSWORD')
app.config['MYSQL_HOST'] = os.environ.get('MYSQL_HOST')
app.config['MYSQL_DB'] = os.environ.get('MYSQL_DB')

app.config['MYSQL_CURSORCLASS'] = 'DictCursor'
conexion = MySQL(app)

jwt = JWTManager(app)
app.config['JWT_SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.secret_key = os.environ.get('SECOND_KEY')

########### FIN BLOQUE CREDENCIALES ############


########### BLOQUE RUTAS BÁSICAS ############
@app.route('/')
def inicio():
    return render_template('inicio.html')
@app.route('/about')
def about():
    return render_template('about.html')
@app.errorhandler(404)
def manejar_404(error):
    return render_template('404.html'), 404
########### FIN BLOQUE RUTAS BÁSICAS ############

########### BLOQUE REGISTER ############
@app.route('/register', methods=['POST'])
def register():
    try:
        cursor = conexion.connection.cursor()

        name = request.form.get('name', '').strip().lower()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        query1 = 'SELECT email FROM users WHERE email = %s'
        cursor.execute(query1,(email,))
        user = cursor.fetchone()
        print('buenas desde query1')

        if not email or not password or not name:
            flash('Ese usuario ya está registrado, inicia sesión')
            return redirect(url_for('do_register'))
        
        password_hash = generate_password_hash(password)

        if user:
            flash('Ese usuario ya está registrado, inicia sesión')
            return redirect(url_for('do_login'))

        
        query2 = 'INSERT INTO users(name,email,password) VALUES(%s,%s,%s)'
        cursor.execute(query2,(name,email,password_hash))
        conexion.connection.commit()
        print('buenas desde query2')

        token = create_access_token(identity=email)

        query3 = 'SELECT * FROM users WHERE email = %s'
        cursor.execute(query3, (email, ))
        full_user = cursor.fetchone()
        print('buenas desde query3')

        session['id'] = full_user['id']
        session['token'] = token

        return redirect(url_for('do_dashboard'))


    except Exception as e:
        print(e)
        return 'Algo ha fallado en el register'
    finally:
        if cursor:
            cursor.close()

@app.route('/register')
def do_register():
    if session.get('token'):
        flash('ya tienes cuenta, no puedes acceder a este sitio')
        return redirect(url_for('do_dashboard'))
    
    return render_template('register.html')
########### FIN BLOQUE REGISTER ############

########### BLOQUE LOGIN ############
@app.route('/login', methods=['POST'])
def login():
    try:
        cursor = conexion.connection.cursor()

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        query1 = 'SELECT password FROM users WHERE email = %s'
        cursor.execute(query1, (email,))
        contrasena = cursor.fetchone()

        if not contrasena:
            flash('Ese usuario no existe, registrate primero')
            return redirect(url_for('do_register'))
        
        password_check = check_password_hash(contrasena['password'], password)

        if not password_check:
            flash('Los datos no coinciden, prueba de nuevo')
            return redirect(url_for('do_login'))
        
        query3 = 'SELECT * FROM users WHERE email = %s'
        cursor.execute(query3, (email, ))
        full_user = cursor.fetchone()

        token = create_access_token(identity=email)
        
        session['id'] = full_user['id']
        session['name'] = full_user['name']
        session['registro'] = full_user['fecha_registro']
        session['login'] = full_user['ultimo_login']
        session['token'] = token

        return redirect(url_for('do_dashboard'))

    except Exception as e:
        print(e)
        return 'Algo ha fallado en el register'
    finally:
        if cursor:
            cursor.close()

@app.route('/login')
def do_login():
    if session.get('token'):
        flash('ya tienes cuenta, no puedes acceder a este sitio')
        return redirect(url_for('do_dashboard'))
    
    return render_template('login.html')
########### FIN BLOQUE LOGIN ############

########### BLOQUE DASHBOARD ############
@app.route('/dashboard')
def do_dashboard():
    try:
        if not session.get('token'):
            flash('No puedes acceder a este sitio, lo sentimos')
            return redirect(url_for('do_register'))
        
        datos = get_dats()

    except Exception as e:
        print(e)
        return 'Algo ha fallado en el register'
    
    return render_template('dashboard.html', datos = datos)
########### FIN BLOQUE DASHBOARD ############

########### BLOQUE favoritos ############
@app.route('/favorites')
def do_favorites():
    if not session.get('token'):
            flash('No puedes acceder a este sitio, lo sentimos')
            return redirect(url_for('do_register'))
    
    return render_template('favoritos.html')
########### FIN BLOQUE favoritos ############

########### BLOQUE LOGOUT ############
@app.route('/logout')
def do_logout():
    if not session.get('token'):
        flash('que sesión vas a cerrar si no has iniciado ninguna?')
        return redirect(url_for('do_login'))
    
    session.clear()
    flash('Hemos cerrado sesión')
    return redirect(url_for('do_login'))

########### FIN BLOQUE LOGOUT ############


if __name__ == '__main__':
    app.run(debug=True)