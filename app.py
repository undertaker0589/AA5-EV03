from flask import Flask, request, jsonify
from flask_mysqldb import MySQL
from werkzeug.security import check_password_hash
from config import Config
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.config.from_object(Config)

mysql = MySQL(app)


@app.route('/api/login', methods=['POST'])
def login():

    # Recibir datos JSON
    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({
            "success": False,
            "message": "Debes enviar un objeto JSON"
        }), 400

    correo = datos.get('correo')
    password = datos.get('password')

    # Validar campos
    if not isinstance(correo, str) or not correo.strip() \
       or not isinstance(password, str) or not password:

        return jsonify({
            "success": False,
            "message": "Correo y contraseña son obligatorios"
        }), 400

    correo = correo.strip()

    # Consultar usuario
    cursor = mysql.connection.cursor()

    try:
        cursor.execute(
            """
            SELECT id, nombre, correo, password, rol
            FROM usuarios
            WHERE correo = %s
            """,
            (correo,)
        )

        usuario = cursor.fetchone()

    finally:
        cursor.close()

    # Validar credenciales
    if not usuario or not check_password_hash(
        usuario['password'], password
    ):
        return jsonify({
            "success": False,
            "message": "Credenciales incorrectas"
        }), 401

    # Login correcto
    return jsonify({
        "success": True,
        "message": "Inicio de sesión exitoso",
        "usuario": {
            "id": usuario['id'],
            "nombre": usuario['nombre'],
            "correo": usuario['correo'],
            "rol": usuario['rol']
        }
    }), 200


@app.route('/api/registro', methods=['POST'])
def registro():

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({"message": "JSON inválido"}), 400

    nombre = datos.get('nombre')
    correo = datos.get('correo')
    password = datos.get('password')

    if not all(isinstance(v, str) and v.strip()
               for v in (nombre, correo, password)):
        return jsonify({"message": "Faltan datos"}), 400

    password_hash = generate_password_hash(password)

    cursor = mysql.connection.cursor()

    try:
        cursor.execute(
            "SELECT id FROM usuarios WHERE correo = %s",
            (correo.strip(),)
        )

        if cursor.fetchone():
            return jsonify({
                "message": "El correo ya está registrado"
            }), 409

        cursor.execute(
            """
            INSERT INTO usuarios (nombre, correo, password)
            VALUES (%s, %s, %s)
            """,
            (nombre.strip(), correo.strip(), password_hash)
        )

        mysql.connection.commit()

    finally:
        cursor.close()

    return jsonify({
        "success": True,
        "message": "Usuario registrado correctamente"
    }), 201


if __name__ == '__main__':
    app.run(debug=True)