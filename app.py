from flask import Flask, url_for
from dotenv import load_dotenv
from flask_paginate import Pagination, get_page_args
from email.message import EmailMessage
from flask_mail import Mail, Message
from flask import flash
from flask import jsonify
from flask import render_template, Response, request, redirect, session
from flaskext.mysql import MySQL
from datetime import datetime, timedelta
from flask import send_from_directory
import secrets
from flask_bootstrap import Bootstrap
import os
import re  # Módulo para trabajar con expresiones regulares
import bcrypt
import ssl
import smtplib
from shapely.geometry import Polygon, Point


app= Flask (__name__)
app.secret_key=os.getenv("SECRET_KEY", "dev-only-change-me")
Bootstrap(app)
mysql= MySQL()
app.config['MYSQL_DATABASE_HOST']='localhost'
app.config['MYSQL_DATABASE_USER']='root'
app.config['MYSQL_DATABASE_PASSWORD']=''
app.config['MYSQL_DATABASE_DB']='sitio'
mysql.init_app(app)

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587  # El puerto para Gmail es 587
app.config['MAIL_USERNAME'] = os.getenv ('GMAIL_USERNAME')  # Tu dirección de correo de Gmail
app.config['MAIL_PASSWORD'] = os.getenv ('PASSWORDG')  # Contraseña de aplicación de Gmail
app.config['MAIL_USE_TLS'] = False  # Desactiva TLS
app.config['MAIL_USE_SSL'] = False  # Desactiva SSL
mail = Mail(app)
# Carga las variables de entorno desde el archivo .env
load_dotenv()

@app.route('/admin/ubicaciones_vacas')
def obtener_ubicaciones_vacas():
    print("Comenzando la función obtener_ubicaciones_vacas")
    inicio_alarma_temp=0
    inicio_alarma=0
    alarmas_activadas = []  # Lista para rastrear las alarmas activadas
    if 'login' not in session:
        return redirect("/admin/login")
    # Recupera todos los registros de tu tabla
    conexion = mysql.connect()
    cursor = conexion.cursor()
    cursor.execute("SELECT Longitud, Latitud, `Id_etiqueta`, Temperatura FROM `datos_vacas2`")
    ubicaciones = cursor.fetchall()
    cursor.execute("SELECT etiqueta FROM `alarma` WHERE desactivar = 1")
    alarmas = cursor.fetchall()
    #print(alarmas)
    conexion.close()   
    geojson_data = {
        "type": "FeatureCollection",
        "features": []
    }
    for longitud, latitud, Id_etiqueta, temperatura in ubicaciones:
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [longitud, latitud]
            },
            "properties": {
                "Id etiqueta": Id_etiqueta,  # Agregamos el campo "ID" a las propiedades del marcador
                "Temperatura": temperatura 
            }
        }
        geojson_data["features"].append(feature)
        vaca_fuera=verificar_coordenadas(Id_etiqueta,latitud,longitud)
        if (temperatura < 20 or temperatura > 37):
            vaca_temp= Id_etiqueta
        else:
            vaca_temp=""
        #print(vaca_fuera)
        vaca_inactiva = ""
        hora_actual = datetime.now()
        if (verificar_inactividad(Id_etiqueta, hora_actual)):
            vaca_inactiva = Id_etiqueta
         # Comprueba las alarmas existentes
        for etiq in alarmas:
            if etiq[0] == vaca_inactiva:
                if vaca_inactiva not in alarmas_activadas:
                    alarmas_activadas.append(vaca_inactiva)
                    hora = datetime.now()
                    conexion = mysql.connect()
                    cursor = conexion.cursor()
                    # Obtener el nombre de la regla desde la solicitud POST del formulario alerta_regla
                    nombre_regla_inac = request.form.get('txtregla', default='inactividad')
                    # Obtener el tipo de alerta desde el formulario alerta_regla
                    tipo_alerta3 = request.form.get('tipoalerta', default='ALERTA 3')
                    # Crear un nombre único incluyendo el tipo de alerta
                    nombre_alerta3 = f"{tipo_alerta3} - {nombre_regla_inac}"
                    cursor.execute("INSERT INTO alarma (nombre_alerta, etiqueta, fecha_hora, desactivar) VALUES (%s, %s, %s, %s)",
                                   (nombre_alerta3, vaca_inactiva, hora, 1))
                    conexion.commit()
                    conexion.close()
                    activar_alarma2("inactividad", vaca_inactiva)
        if not alarmas :
            if (vaca_fuera != ""):
                conexion = mysql.connect()
                cursor = conexion.cursor()
                hora=datetime.now()
                # Obtener el nombre de la regla desde la solicitud POST del formulario alerta_regla
                nombre_regla = request.form.get('txtregla', default='posición')
                # Obtener el tipo de alerta desde el formulario alerta_regla
                tipo_alerta = request.form.get('tipoalerta', default='ALERTA 1')
                # Crear un nombre único incluyendo el tipo de alerta
                nombre_alerta = f"{tipo_alerta} - {nombre_regla}"
                cursor.execute("INSERT INTO alarma (nombre_alerta, etiqueta, fecha_hora, desactivar)VALUES (%s,%s,%s,%s)",(nombre_alerta,Id_etiqueta,hora,1))
                conexion.commit()
                conexion.close()
                activar_alarma2("pos",Id_etiqueta)
            if (vaca_temp != "" and vaca_temp != vaca_fuera):
                conexion = mysql.connect()
                cursor = conexion.cursor()
                hora=datetime.now()
                # Obtener el nombre de la regla desde la solicitud POST del formulario alerta_regla
                nombre_regla_temp = request.form.get('txtregla', default='temperatura')
                # Obtener el tipo de alerta desde el formulario alerta_regla
                tipo_alerta2 = request.form.get('tipoalerta', default='ALERTA 2')
                # Crear un nombre único incluyendo el tipo de alerta
                nombre_alerta2 = f"{tipo_alerta2} - {nombre_regla_temp}"
                cursor.execute("INSERT INTO alarma (nombre_alerta, etiqueta, fecha_hora, desactivar)VALUES (%s,%s,%s,%s)",(nombre_alerta2,Id_etiqueta,hora,1))
                conexion.commit()
                conexion.close()
                activar_alarma2("temp",Id_etiqueta)
        else:
            if (vaca_fuera != ""):
                for etiq in alarmas:
                    #print(etiq)
                    if (etiq[0]==vaca_fuera):
                        #print("vaca afuera con alarma")
                        inicio_alarma=0
                        break
                    else:
                        #print("vaca afuera sin alarma")
                        inicio_alarma=1
            if (vaca_temp != "" and vaca_temp != vaca_fuera):
                for etiq in alarmas:
                    #print(etiq)
                    if (etiq[0]==vaca_temp):
                        #print("vaca afuera con alarma")
                        inicio_alarma_temp=0
                        break
                    else:
                        #print("vaca afuera sin alarma")
                        inicio_alarma_temp=1                       
                if (inicio_alarma==1):
                    hora=datetime.now()
                    conexion = mysql.connect()
                    cursor = conexion.cursor()
                    # Obtener el nombre de la regla desde la solicitud POST del formulario alerta_regla
                    nombre_regla = request.form.get('txtregla', default='posición')
                    # Obtener el tipo de alerta desde el formulario alerta_regla
                    tipo_alerta = request.form.get('tipoalerta', default='ALERTA 1')
                    # Crear un nombre único incluyendo el tipo de alerta
                    nombre_alerta = f"{tipo_alerta} - {nombre_regla}"
                    cursor.execute("INSERT INTO alarma (nombre_alerta, etiqueta, fecha_hora, desactivar)VALUES (%s,%s,%s,%s)",(nombre_alerta,Id_etiqueta,hora,1))
                    conexion.commit()
                    conexion.close()
                    activar_alarma2("pos",Id_etiqueta)
                if (inicio_alarma_temp==1):
                    hora=datetime.now()
                    conexion = mysql.connect()
                    cursor = conexion.cursor()
                    # Obtener el nombre de la regla desde la solicitud POST del formulario alerta_regla
                    nombre_regla_temp = request.form.get('txtregla', default='temperatura')
                    # Obtener el tipo de alerta desde el formulario alerta_regla
                    tipo_alerta2 = request.form.get('tipoalerta', default='ALERTA 2')
                    # Crear un nombre único incluyendo el tipo de alerta
                    nombre_alerta2 = f"{tipo_alerta2} - {nombre_regla_temp}"
                    cursor.execute("INSERT INTO alarma (nombre_alerta, etiqueta, fecha_hora, desactivar)VALUES (%s,%s,%s,%s)",(nombre_alerta2,Id_etiqueta,hora,1))
                    conexion.commit()
                    conexion.close()
                    activar_alarma2("temp",Id_etiqueta)               
    return jsonify(geojson_data)
def verificar_inactividad(Id_etiqueta, hora_actual):
    print("Verificando inactividad para etiqueta:", Id_etiqueta)
    conexion = mysql.connect()
    cursor = conexion.cursor()
    cursor.execute("SELECT MAX(Fecha) FROM historial_movimientos_vacas WHERE Id_etiqueta = %s", (Id_etiqueta,))
    fecha_ultima_actividad = cursor.fetchone()[0]
    conexion.close()

    if fecha_ultima_actividad:
        fecha_ultima_actividad = datetime.strptime(str(fecha_ultima_actividad), "%Y-%m-%d %H:%M:%S")
        diferencia_tiempo = hora_actual - fecha_ultima_actividad
        print("Diferencia de tiempo:", diferencia_tiempo)
        if diferencia_tiempo > timedelta(seconds=10):
            return True
    return False
def activar_alarma2(alerta,etiq):
    # Obtén el correo seleccionado desde el formulario
    contactos=""
    if (alerta=="pos"):
        conexion = mysql.connect()
        cursor = conexion.cursor()
        cursor.execute("SELECT Contacto FROM alerta_regla WHERE Tipo_de_alerta = 'ALERTA 1'")
        contactos = cursor.fetchall()
        conexion.close()
        print(contactos)
    elif (alerta=="temp"):
        conexion = mysql.connect()
        cursor = conexion.cursor()
        cursor.execute("SELECT Contacto FROM alerta_regla WHERE Tipo_de_alerta = 'ALERTA 2'")
        contactos = cursor.fetchall()
        #print(contactos)
        conexion.close()
    elif (alerta == "inactividad"):
        conexion = mysql.connect()
        cursor = conexion.cursor()
        cursor.execute("SELECT Contacto FROM alerta_regla WHERE Tipo_de_alerta = 'ALERTA 3'")
        contactos = cursor.fetchall()
        #print(contactos)
        conexion.close()
    if (contactos != ""):
        for destinatario in contactos:
            print(destinatario)
            # Configura los detalles del correo electrónico
            email_sender = os.getenv("GMAIL_USERNAME")
            passwordg = os.getenv("PASSWORDG")
            email_reciver = destinatario[0]  # Usar el destinatario seleccionado en el formulario
            subject = "Alarma Activada"
            if (alerta=="temp"):
                body = f"Se ha activado la alarma de temperatura para la vaca de etiqueta {etiq}"
            elif (alerta=="pos"):
                body = f"Se ha activado la alarma de posicion para la vaca de etiqueta {etiq}"
            elif (alerta == "inactividad"):
                body = f"La vaca de etiqueta {etiq} ha estado inactiva durante al menos 10 segundos."
            else: 
                body = "Se ha activado la alarma"

            # Crear un objeto de mensaje de correo electrónico
            em = EmailMessage()
            em["From"] = email_sender
            em["To"] = email_reciver
            em["Subject"] = subject
            em.set_content(body)

            # Configurar el contexto SSL
            context = ssl.create_default_context()

            try:
                # Iniciar la conexión SMTP y enviar el correo electrónico
                with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smpt:
                    smpt.login(email_sender, passwordg)
                    smpt.sendmail(email_sender, email_reciver, em.as_string())
                    print("correos enviados")
                #return 'Alarma activada y notificación enviada por correo electrónico.'
            except Exception as e:
                print("error envio de correos")
                #return f'Error al enviar el correo: {str(e)}'

@app.route('/admin/alerta_reglap/desactivar', methods=['POST'])
def desactivar_alarma():
    if 'login' not in session:
        return redirect("/admin/login")

    etiqueta = request.form['desactivar']  # Cambia a la etiqueta correcta

    # Realiza una consulta para obtener el estado actual de la alarma desde la base de datos
    conexion = mysql.connect()
    cursor = conexion.cursor()
    cursor.execute("SELECT desactivar FROM alarma WHERE etiqueta = %s", (etiqueta,))
    resultado = cursor.fetchone()

    if resultado:
        estado_actual = resultado[0]
        # Cambia el estado de la alarma (activa a desactivada o viceversa)
        nueva_desactivar = 0 if estado_actual == 1 else 1

        # Actualiza la columna "desactivar" en la base de datos solo para la alerta específica
        cursor.execute("UPDATE alarma SET desactivar = %s WHERE etiqueta = %s", (nueva_desactivar, etiqueta))
        conexion.commit()
        conexion.close()

    # Vuelve a cargar la página de la lista de alarmas
    return redirect("/admin/alarma_not")
        
@app.route('/activar_alarma', methods=['POST']) # alamra de prueba
def activar_alarma():
    # Obtén el correo seleccionado desde el formulario
    destinatario = request.form.get('txtContactos')

    # Aquí puedes implementar la lógica para activar la alarma (si es necesario)

    # Configura los detalles del correo electrónico
    email_sender = os.getenv("GMAIL_USERNAME")
    passwordg = os.getenv("PASSWORDG")
    email_reciver = destinatario  # Usar el destinatario seleccionado en el formulario
    subject = "Alarma Activada"
    body = "Se ha activado la alarma "

    # Crear un objeto de mensaje de correo electrónico
    em = EmailMessage()
    em["From"] = email_sender
    em["To"] = email_reciver
    em["Subject"] = subject
    em.set_content(body)

    # Configurar el contexto SSL
    context = ssl.create_default_context()

    try:
        # Iniciar la conexión SMTP y enviar el correo electrónico
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smpt:
            smpt.login(email_sender, passwordg)
            smpt.sendmail(email_sender, email_reciver, em.as_string())

        return 'Alarma activada y notificación enviada por correo electrónico.'
    except Exception as e:
        return f'Error al enviar el correo: {str(e)}'

polygon_coords = [
    (-71.96450792333299,5.538133599035121),
    (-71.95785529200131,5.534405240267234),
    (-71.94186816835185,5.54696613675435),
    (-71.9421944821272,5.547550740290348),
    (-71.94281786912659,5.548178734686318),
    (-71.9429708845088,5.549055550457767),
    (-71.94361063889542,5.549585907617684),
    (-71.94488751983336,5.5502259598874),
    (-71.94844680385728,5.551126478384306),
    (-71.94868506078039,5.551269346498942),
    (-71.95139702126001,5.551909175499262),
    (-71.95822461784128,5.553589675429138),
    (-71.95823271796635,5.553425236450566),
    (-71.95867367152194,5.551704533926881),
    (-71.95908145324451,5.550220008169959),
    (-71.95938137149446,5.548339790255441),
    (-71.95971963050857,5.545706554293887),
    (-71.96086597778256,5.545625990484951),
    (-71.96160704814348,5.545273186002661),
    (-71.96273204316256,5.545302248544318),
    (-71.96362943851271,5.543366499610529),
    (-71.96369520479777,5.543174343094365),
    (-71.96436049873817,5.542659012464029),
    (-71.96440588789922,5.541569413223756),
    (-71.96439694349696,5.540942289188451),
    (-71.96436117573849,5.54035731033234),
    (-71.96435181796987,5.540042940150514),
    (-71.9644268420187,5.539280557122738),
    (-71.96450792333299,5.538133599035121),
    ]

polygon = Polygon(polygon_coords)

def verificar_coordenadas(etiqueta, latitud, longitud):
    point = Point(longitud, latitud)

    if polygon.contains(point):
        #print (f"La etiqueta {etiqueta} está dentro del polígono.")
        return ""
    else:
        return etiqueta     

@app.route('/admin/alarma_not')
def alarma_not():
    if not 'login' in session:
        return redirect("/admin/login")
   # Recupera todos los registros de tu tabla (sin paginación)
    conexion = mysql.connect()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM `alarma`")
    alert_reglap = cursor.fetchall()
    print(alert_reglap)
    conexion.close()
    return render_template('admin/alarma_not.html', alert_reglap=alert_reglap, Npag="alarma", título="ALERTAS")

@app.route('/admin/etiquetas')
def admin_etiquetas():
    if not 'login' in session:
        return redirect("/admin/login")
   # Recupera todos los registros de tu tabla (sin paginación)
    conexion = mysql.connect()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM `historyceres`")
    etiquetas = cursor.fetchall()
    conexion.close()
    # Configura la paginación
    page, per_page, offset = get_page_args(page_parameter='page', per_page_parameter='per_page')
    total = len(etiquetas)
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')

    # Calcula los límites de los registros a mostrar
    start = offset
    end = offset + per_page
    etiquetas_paginadas = etiquetas[start:end]

    return render_template('admin/etiquetas.html', etiquetas=etiquetas_paginadas, pagination=pagination)

@app.route('/')
def inicio():
    return render_template('sitio/index.html')

@app.route('/verificar_correo', methods=['GET', 'POST'])
def verificar_correo():
    if request.method == 'POST':
        codigo_ingresado = request.form['codigo_verificacion']
        correo = session.get('correo')  # Recupera el correo electrónico del usuario actual desde la sesión
        print("Correo de sesión:", correo)  # Agrega esto para verificar el valor del correo

        # Verifica si el código ingresado coincide con el código almacenado en la base de datos
        conexion = mysql.connect()
        cursor = conexion.cursor()
        cursor.execute("SELECT codigo_verificacion FROM usuarios WHERE correo=%s", (correo,))
        codigo_guardado = cursor.fetchone()
        print("Código guardado en la base de datos:", codigo_guardado)

        if codigo_guardado and codigo_ingresado == codigo_guardado[0]:
            # Marca la cuenta como verificada
            cursor.execute("UPDATE usuarios SET verificado=1 WHERE correo=%s", (correo,))
            conexion.commit()
            conexion.close()
            return redirect("/admin/login")  # Redirige al usuario a la página de inicio
        else:
            print("Código ingresado incorrecto:", codigo_ingresado)
            return render_template('admin/verificar_correo.html', mensaje="Código de verificación incorrecto")
    else:
        return render_template('admin/verificar_correo.html')

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        # Obtén los datos enviados desde el formulario
        nombre = request.form['txtNombre']
        apellidos = request.form['txtApellidos']
        correo = request.form['txtCorreo']
        contraseña = request.form['txtPassword']
         # Verifica si el correo ya existe en la base de datos
        conexion = mysql.connect()
        cursor = conexion.cursor()
        cursor.execute("SELECT correo FROM usuarios WHERE correo=%s", (correo,))
        existe_correo = cursor.fetchone()
        conexion.close()

        if existe_correo:
            return render_template('sitio/registro.html', mensaje="El correo electrónico ya está en uso. Por favor, elija otro.")
        
        # Hash de la contraseña
        hashed_password = bcrypt.hashpw(contraseña.encode('utf-8'), bcrypt.gensalt())
        
        # Genera un código de verificación único
        codigo_verificacion = secrets.token_urlsafe(16)
          # Configura la variable de sesión con el correo electrónico del usuario
        session['correo'] = correo  # Aquí es donde debes agregarlo
        print("Correo en la sesión:", session['correo'])
        
        # Verificar que la contraseña cumple con ciertos criterios
        if len(contraseña) < 6:
            return render_template('sitio/registro.html', mensaje="La contraseña debe tener al menos 6 caracteres.")
        
        if not re.search(r"[a-zA-Z]", contraseña) or not re.search(r"\d", contraseña) or not re.search(r"[!@#$%^&*]", contraseña):
            return render_template('sitio/registro.html', mensaje="La contraseña debe contener al menos una letra, un número y un caracter especial.")
        
        # Inserta los datos en la tabla de usuarios
        conexion = mysql.connect()
        cursor = conexion.cursor()
        cursor.execute("INSERT INTO usuarios (nombre, apellidos, correo, contraseña, codigo_verificacion, rol) VALUES (%s, %s, %s, %s, %s,'administrador')", (nombre, apellidos, correo, hashed_password, codigo_verificacion))
        conexion.commit()
        conexion.close()
        
        # Envía un correo electrónico al usuario con el código de verificación y un enlace a la página de verificación
        email_sender = app.config['MAIL_USERNAME']
        email_password = app.config['MAIL_PASSWORD']
        
        em = EmailMessage()
        em["From"] = email_sender
        em["To"] = correo
        em["Subject"] = "Verificación de Correo Electrónico"
        em.set_content(f"Su código de verificación es: {codigo_verificacion}")
        
        verificacion_url = url_for('verificar_correo', _external=True)
        em.add_alternative(f"<p>Su código de verificación es: {codigo_verificacion}</p><p>Por favor, verifique su correo electrónico <a href='{verificacion_url}'>aquí</a></p>", subtype='html')
        
        context = ssl.create_default_context()
        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smtp:
                smtp.login(email_sender, email_password)
                smtp.send_message(em)
        except Exception as e:
            print("Error al enviar el correo:", str(e))
            return render_template('sitio/registro.html', mensaje="Error al enviar el correo de verificación.")
        
        # Mostrar mensaje de registro exitoso
        mensaje = "Registro exitoso. Se ha enviado un correo electrónico con un código de verificación."

        # Redirige al usuario a la página de registro exitoso
        return render_template('sitio/registro.html', mensaje=mensaje)
    else:
        return render_template('sitio/registro.html')
        
@app.route('/admin/registro_propietario', methods=['GET', 'POST'])
def registro_propietario():
    if "tipo_usuario" not in session or not 'login' in session:
        return redirect("/admin/login")
    # Verificar el tipo de usuario almacenado en la sesión
    tipo_usuario = session.get("tipo_usuario")
    
    # Verificar que el tipo de usuario sea "administrador" para permitir el registro de propietarios
    if tipo_usuario != "administrador":
        return render_template('admin/login.html', mensaje="Acceso no autorizado")
    if request.method == 'POST':
        # Obtén los datos enviados desde el formulario de registro de propietario
        nombre = request.form['txtNombres']
        apellidos = request.form['txtApellidoss']
        correo = request.form['txtCorreos']
        contraseña = request.form['txtPasswords']

        # Realiza las validaciones y lógica de registro de propietarios aquí, por ejemplo, verificar si el correo ya existe en la base de datos
        conexion = mysql.connect()
        cursor = conexion.cursor()
        cursor.execute("SELECT correo FROM usuarios WHERE correo=%s", (correo,))
        existe_correo = cursor.fetchone()
    
        if existe_correo:
            conexion.close()
            return render_template('admin/registro_propietario.html',Npag="Agregar Usuario",título="Agregar Usuario" ,mensaje="El correo electrónico ya está en uso. Por favor, elija otro.")
    
        # Hash de la contraseña
        hashed_password = bcrypt.hashpw(contraseña.encode('utf-8'), bcrypt.gensalt())
    
        # Genera un código de verificación único
        codigo_verificacion = secrets.token_urlsafe(16)
        # Configura la variable de sesión con el correo electrónico del usuario
        session['correo'] = correo  # Aquí es donde debes agregarlo
        print("Correo en la sesión:", session['correo'])
        # Inserta los datos en la tabla de usuarios con el rol "propietario"
        cursor.execute("INSERT INTO usuarios (nombre, apellidos, correo, contraseña, codigo_verificacion, rol) VALUES (%s, %s, %s, %s, %s, 'propietario')", (nombre, apellidos, correo, hashed_password, codigo_verificacion))
        conexion.commit()
        conexion.close()

        # Envía un correo electrónico al usuario solo si el registro es exitoso
        email_sender = app.config['MAIL_USERNAME']
        email_password = app.config['MAIL_PASSWORD']
            
        em = EmailMessage()
        em["From"] = email_sender
        em["To"] = correo
        em["Subject"] = "Verificación de Correo Electrónico"
        em.set_content(f"Su código de verificación es: {codigo_verificacion}")
            
        verificacion_url = url_for('verificar_correo', _external=True)
        em.add_alternative(f"<p>Su código de verificación es: {codigo_verificacion}</p><p>Por favor, verifique su correo electrónico <a href='{verificacion_url}'>aquí</a></p>", subtype='html')
            
        context = ssl.create_default_context()
        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smtp:
                smtp.login(email_sender, email_password)
                smtp.send_message(em)
        except Exception as e:
            # Manejar errores al enviar el correo
            print("Error al enviar el correo:", str(e))
            return render_template('admin/registro_propietario.html', mensaje="Error al enviar el correo de verificación.")
        
        # Mostrar mensaje de registro exitoso
        mensaje = "Registro exitoso. Se ha enviado un correo electrónico con un código de verificación."

        # Redirige al usuario a la página de registro exitoso
        return render_template('admin/registro_propietario.html', Npag="Agregar Usuario",título="Agregar Usuario",mensaje=mensaje)
    else:
        return render_template('admin/registro_propietario.html',Npag="Agregar Usuario",título="Agregar Usuario")

@app.route('/admin/eliminar_propietario', methods=['POST'])
def eliminar_propietario():
    if "tipo_usuario" not in session or not 'login' in session:
        return redirect("/admin/login")
    
    # Verificar el tipo de usuario almacenado en la sesión
    tipo_usuario = session.get("tipo_usuario")
    
    # Verificar que el tipo de usuario sea "administrador" para permitir la eliminación de propietarios
    if tipo_usuario != "administrador":
        return render_template('admin/login.html', mensaje="Acceso no autorizado")
    
    if request.method == 'POST':
        # Obtén el correo del usuario a eliminar desde el formulario
        correo_a_eliminar = request.form['eliminarCorreo']
        
        # Realiza la eliminación del usuario en la base de datos
        conexion = mysql.connect()
        cursor = conexion.cursor()
        
        # Verifica si el usuario existe en la base de datos
        cursor.execute("SELECT correo, rol FROM usuarios WHERE correo=%s", (correo_a_eliminar,))
        usuario = cursor.fetchone()
        
        if not usuario:
            conexion.close()
            return render_template('admin/registro_propietario.html', mensaje="El usuario no existe en la base de datos.",Npag="Agregar Usuario",título="Agregar Usuario")
        
        # Verifica el rol del usuario antes de eliminarlo
        if usuario[1] == 'propietario':
            # Realiza la eliminación del propietario
            cursor.execute("DELETE FROM usuarios WHERE correo=%s", (correo_a_eliminar,))
            conexion.commit()
            mensaje = f"Usuario con correo {correo_a_eliminar} eliminado con éxito."
        else:
            mensaje = "No tienes permiso para eliminar a este usuario."
        
        conexion.close()
        
        return render_template('admin/registro_propietario.html', mensaje=mensaje,Npag="Agregar Usuario",título="Agregar Usuario")
    
    # Si la solicitud no es POST, redirige nuevamente a la página de registro de propietarios
    return redirect('/admin/registro_propietario',Npag="Agregar Usuario",título="Agregar Usuario")

@app.route('/beneficios')
def beneficios():
    return render_template('sitio/beneficios.html')

@app.route('/admin/')
def admin_index():
    if not 'login' in session:
        return redirect("/admin/login")
    return render_template('admin/mapa.html')

@app.route('/admin/login')
def admin_login():
    return render_template('admin/login.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login_post():
    _usuario = request.form['txtUsuario']
    _password = request.form['txtPassword']

    # Verificar si el usuario existe en la base de datos
    conexion = mysql.connect()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE correo=%s", (_usuario,))
    usuario_encontrado = cursor.fetchone()
    conexion.close()

    if usuario_encontrado:
        # Verificar la contraseña
        if bcrypt.checkpw(_password.encode('utf-8'), usuario_encontrado[3].encode('utf-8')):
            # Guardar la información del usuario en la sesión
            session["tipo_usuario"] = usuario_encontrado[6]
            session["login"] = True

            # Obtener el nombre y apellidos del usuario
            nombre = usuario_encontrado[0]  # Cambiar el índice a 0 para el nombre
            apellidos = usuario_encontrado[1]  # Cambiar el índice a 1 para los apellidos

            # Almacenar el nombre completo del usuario en una variable de sesión temporal
            nombre_completo = f"{nombre} {apellidos}"
            session["nombre_completo"] = nombre_completo

            # Obtener las iniciales del primer nombre y el primer apellido y almacenarlas en la sesión
            primer_nombre = nombre.split(' ')[0]
            primer_apellido = apellidos.split(' ')[0]
            session["usuario"] = f"{primer_nombre[0].upper()}{primer_apellido[0].upper()}"
            session["correo"] = usuario_encontrado[2]  # Guardar el correo del usuario en la sesión
            return redirect("/admin")
        else:
            return render_template('admin/login.html', mensaje="Contraseña incorrecta")
    else:
        return render_template('admin/login.html', mensaje="El usuario no existe")
    
# Función para recuperar contraseña
def enviar_correo_recuperacion(correo, token):
    email_sender = app.config['MAIL_USERNAME']
    email_password = app.config['MAIL_PASSWORD']
    
    em = EmailMessage()
    em["From"] = email_sender
    em["To"] = correo
    em["Subject"] = "Recuperación de Contraseña"
    em.set_content(f"Para restablecer tu contraseña, haz clic en el siguiente enlace: http://127.0.0.1:5000/restablecer-contrasena/{token}")

    context = ssl.create_default_context()
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smtp:
            smtp.login(email_sender, email_password)
            smtp.send_message(em)
    except Exception as e:
        print("Error al enviar el correo:", str(e))
@app.route('/recuperar-contraseña', methods=['GET', 'POST'])
def recuperar_contrasena():
    if request.method == 'POST':
        correo = request.form['txtCorreo']
        # Verifica si el correo existe en la base de datos
        conexion = mysql.connect()
        cursor = conexion.cursor()
        cursor.execute("SELECT correo FROM usuarios WHERE correo=%s", (correo,))
        existe_correo = cursor.fetchone()
        
        if existe_correo:
            # Genera un token único
            token = secrets.token_urlsafe(16)
            
            # Guarda el token en la base de datos junto con la marca de tiempo de expiración
            expiracion = datetime.now() + timedelta(hours=1)  # Ejemplo: el enlace expirará en 1 hora
            cursor.execute("INSERT INTO tokens_recuperacion (correo, token, expiracion) VALUES (%s, %s, %s)", (correo, token, expiracion))
            conexion.commit()
            
            # Envía el correo electrónico de recuperación con el enlace
            enviar_correo_recuperacion(correo, token)
            
            mensaje = "Se ha enviado un correo electrónico con las instrucciones de recuperación."
        else:
            mensaje = "El correo electrónico no existe en nuestra base de datos."
        
        conexion.close()
        return render_template('sitio/recuperar_contrasena.html', mensaje=mensaje)
    else:
        return render_template('sitio/recuperar_contrasena.html')
    
@app.route('/restablecer-contrasena/<token>', methods=['GET', 'POST'])
def restablecer_contrasena(token):
    if request.method == 'POST':
        nueva_contrasena = request.form['txtNuevaContrasena']
        confirmar_contrasena = request.form['txtConfirmarContrasena']
        
        if nueva_contrasena != confirmar_contrasena:
            mensaje = "Las contraseñas no coinciden. Inténtalo de nuevo."
            return render_template('sitio/restablecer_contrasena.html', mensaje=mensaje, token=token)
        
        # Verifica el token en la base de datos
        conexion = mysql.connect()
        cursor = conexion.cursor()
        cursor.execute("SELECT correo, expiracion FROM tokens_recuperacion WHERE token = %s", (token,))
        resultado = cursor.fetchone()
        conexion.close()
        
        if resultado:
            correo = resultado[0]
            expiracion = resultado[1]
            
            # Verifica que el token no haya expirado
            if expiracion > datetime.now():
                # Actualiza la contraseña del usuario en la base de datos
                hashed_password = bcrypt.hashpw(nueva_contrasena.encode('utf-8'), bcrypt.gensalt())
                conexion = mysql.connect()
                cursor = conexion.cursor()
                cursor.execute("UPDATE usuarios SET contraseña = %s WHERE correo = %s", (hashed_password, correo))
                conexion.commit()
                conexion.close()
                
                # Elimina el token de recuperación de la base de datos
                conexion = mysql.connect()
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM tokens_recuperacion WHERE token = %s", (token,))
                conexion.commit()
                conexion.close()
                
                # Redirige al usuario a una página de éxito o inicio de sesión
                return render_template('admin/login.html', mensaje="Contraseña restablecida con éxito. Inicia sesión con tu nueva contraseña.")
            else:
                mensaje = "El token de recuperación ha expirado. Por favor, solicita un nuevo enlace de recuperación."
        else:
            mensaje = "El token de recuperación no es válido."
        
        return render_template('sitio/restablecer_contrasena.html', mensaje=mensaje, token=token)
    
    return render_template('sitio/restablecer_contrasena.html', token=token)

@app.route('/admin/cerrar')
def admin_cerrar():
    session.clear()
    return redirect('/admin/login')

@app.route('/admin/alerta_regla')
def admin_alerta_regla():
    if not 'login' in session:
        return redirect("/admin/login")
    conexion=mysql.connect()
    cursor=conexion.cursor()
    # Obtén los datos de alerta
    cursor.execute("SELECT `Correo` FROM `alerta`")
    numerocont = cursor.fetchall()
    # Obtén los datos de alerta_regla
    cursor.execute("SELECT * FROM `alerta_regla`")
    alerta_regla=cursor.fetchall()
    conexion.commit()
    conexion.close()
    print (alerta_regla)
    return render_template('admin/alerta_regla.html',alerta_regla=alerta_regla, numerocont=numerocont)

@app.route('/admin/alerta_regla/guardar', methods=['post'])
def admin_alerta_regla_guardar():
    if not 'login' in session:
        return redirect("/admin/login")
    _regla=request.form['txtregla']
    _tipoalerta=request.form['tipoalerta']
    _txtContactos=request.form['txtContactos']
    sql="INSERT INTO `alerta_regla` (`id_regla`, `Nombre de la regla`, `Tipo_de_alerta`, `Contacto`) VALUES (NULL,%s,%s,%s);"
    datos= (_regla,_tipoalerta,_txtContactos)
    conexion= mysql.connect()
    cursor=conexion.cursor()
    cursor.execute(sql,datos)
    conexion.commit()
    print(_regla)
    print(_tipoalerta)
    print(_txtContactos)
    return redirect('/admin/alerta_regla')

@app.route('/admin/alerta_regla/borrar', methods=['post'])
def admin_alerta_regla_borrar():
    if not 'login' in session:
        return redirect("/admin/login")
    _idreg=request.form['txtidreg']
    print(_idreg)
    conexion=mysql.connect()
    cursor=conexion.cursor()
    cursor.execute("SELECT `id_regla` FROM `alerta_regla` WHERE  `id_regla`=%s",(_idreg))
    alert_regla=cursor.fetchall()
    conexion.commit()
    print (alert_regla)
    conexion=mysql.connect()
    cursor=conexion.cursor()
    cursor.execute("DELETE  FROM `alerta_regla` WHERE  `id_regla`=%s",(_idreg))
    conexion.commit()
    return redirect('/admin/alerta_regla')

@app.route('/admin/alerta')
def admin_alerta():
    if not 'login' in session:
        return redirect("/admin/login")
    conexion=mysql.connect()
    cursor=conexion.cursor()
    cursor.execute("SELECT * FROM `alerta`")
    alerta=cursor.fetchall()
    conexion.commit()
    print (alerta)
    return render_template('admin/alerta.html',alerta=alerta)

@app.route('/admin/alerta/guardar', methods=['post'])
def admin_alerta_guardar():
    if not 'login' in session:
        return redirect("/admin/login")
    _name=request.form['txtname']
    _correo=request.form['txtcorreo']
    _telf=request.form['txtelf']
    _wapp=request.form['txtwapp']
    sql="INSERT INTO `alerta` (`id_contacto`,`Nombre`, `Correo`, `Teléfono`, `WhatsApp`) VALUES (NULL,%s,%s,%s,%s);"
    datos= (_name,_correo,_telf,_wapp)
    conexion= mysql.connect()
    cursor=conexion.cursor()
    cursor.execute(sql,datos)
    conexion.commit()
    print(_name)
    print(_correo)
    print(_telf)
    print(_wapp)
    return redirect('/admin/alerta')

@app.route('/admin/alerta/borrar', methods=['post'])
def admin_alerta_borrar():
    if not 'login' in session:
        return redirect("/admin/login")
    _idco=request.form['txtidco']
    print(_idco)
    conexion=mysql.connect()
    cursor=conexion.cursor()
    cursor.execute("SELECT `id_contacto` FROM `alerta` WHERE  `id_contacto`=%s",(_idco))
    alert=cursor.fetchall()
    conexion.commit()
    print (alert)
    conexion=mysql.connect()
    cursor=conexion.cursor()
    cursor.execute("DELETE  FROM `alerta` WHERE  `id_contacto`=%s",(_idco))
    conexion.commit()
    return redirect('/admin/alerta')

@app.route('/admin/datos_adicionales')
def admin_datos_adicionales():
    if not 'login' in session:
        return redirect("/admin/login")
    conexion=mysql.connect()
    cursor=conexion.cursor()
      # Obtén los datos de historyceres
    cursor.execute("SELECT `ID Etiqueta` FROM `historyceres`")
    etiquetasadi = cursor.fetchall()
    # Obtén los datos de datosa
    cursor.execute("SELECT * FROM `datosa`")
    datosa=cursor.fetchall()
    conexion.commit()
    conexion.close()
    print (datosa)
    return render_template('admin/datos_adicionales.html',datosa=datosa,  etiquetasadi=etiquetasadi)  

@app.route('/admin/datos_adicionales/guardar', methods=['post'])
def admin_datos_adicionales_guardar():
    if not 'login' in session:
        return redirect("/admin/login")
    _etiqueta=request.form['txtidetiqueta']
    _raza=request.form['txtraza']
    _nacimiento=request.form['txtnacimiento']
    _peso=request.form['txtpeso']
    _alimentación=request.form['txtalimentación']
    _produccion=request.form['txtproduccionleche']
    _consumo=request.form['txtconsumo']
    _sexo=request.form['txtsexo']
    sql="INSERT INTO `datosa` (`ID Etiqueta`, `Raza`, `Fecha De Nacimiento`, `Peso Actual`, `Tipo Alimentación`, `producción de leche`, `Consumo`, `Sexo`) VALUES (%s,%s,%s,%s,%s,%s,%s,%s);"
    datos= ( _etiqueta,_raza,_nacimiento,_peso,_alimentación,_produccion,_consumo,_sexo)
    conexion= mysql.connect()
    cursor=conexion.cursor()
    cursor.execute(sql,datos)
    conexion.commit()
    print(_etiqueta)
    print(_raza)
    print(_nacimiento)
    print(_peso)
    print(_alimentación)
    print(_produccion)
    print(_consumo)
    print(_sexo)
    return redirect('/admin/datos_adicionales')

@app.route('/admin/datos_adicionales/borrar', methods=['post'])
def admin_datos_adicionales_borrar():
    if not 'login' in session:
        return redirect("/admin/login")
    _idet=request.form['txtIDET']
    print(_idet)
    conexion=mysql.connect()
    cursor=conexion.cursor()
    cursor.execute("SELECT `ID Etiqueta` FROM `datosa` WHERE  `ID Etiqueta`=%s",(_idet))
    datos=cursor.fetchall()
    conexion.commit()
    print (datos)
    conexion=mysql.connect()
    cursor=conexion.cursor()
    cursor.execute("DELETE  FROM `datosa` WHERE  `ID Etiqueta`=%s",(_idet))
    conexion.commit()
    return redirect('/admin/datos_adicionales')

@app.route('/admin/conexión/descargar', methods=['POST', 'GET'])
def descargar_datos():
    if not 'login' in session:
        return redirect("/admin/login")
    # Verificar el tipo de usuario almacenado en la sesión
    tipo_usuario = session.get("tipo_usuario")
    
    # Verificar que el tipo de usuario sea "administrador" para permitir el acceso a la página de descarga de datos
    if tipo_usuario != "administrador":
        return render_template('admin/login.html', mensaje="Acceso no autorizado")
    
    if request.method == 'POST':
        tabla_seleccionada = request.form['tablaSeleccionada']
        
        # Consulta SQL para obtener los datos de la tabla seleccionada
        conexion = mysql.connect()
        cursor = conexion.cursor()
        cursor.execute(f"SELECT * FROM `{tabla_seleccionada}`")
        datos = cursor.fetchall()
        nombre_archivo = f"datos_{tabla_seleccionada}.csv"
        conexion.close()
        
        # Generar un archivo CSV en memoria
        if tabla_seleccionada == 'conexión_etiqueta':
            csv_data = "ID Etiqueta,Tipo de Sensor,Nombre de Sensor,Dirección del Sensor,RFID\n"
            for fila in datos:
                csv_data += f"{fila[0]},{fila[1]},{fila[2]},{fila[3]},{fila[4]}\n"
            nombre_archivo = "datos_conexión_etiqueta.csv"
        elif tabla_seleccionada == 'datosa':
            csv_data = "ID Etiqueta,Raza,Fecha de Nacimiento,Peso Actual,Tipo Alimentación,Producción de Leche,Consumo,Sexo\n"
            for fila in datos:
                csv_data += f"{fila[0]},{fila[1]},{fila[2]},{fila[3]},{fila[4]},{fila[5]},{fila[6]},{fila[7]}\n"
            nombre_archivo = "datos_datosa.csv"
        elif tabla_seleccionada == 'historial_movimientos_vacas':
            csv_data = "Id_etiqueta,Latitud,Longitud,Temperatura,Fecha\n"
            for fila in datos:
                csv_data += f"{fila[0]},{fila[1]},{fila[2]},{fila[3]},{fila[4]}\n"
            nombre_archivo = "datos_historial_movimientos_vacas.csv"
        else:
            return "Tabla no válida"
        # Devolver el archivo CSV como respuesta para descargar
        response = Response(csv_data, mimetype='text/csv')
        response.headers["Content-Disposition"] = f"attachment; filename={nombre_archivo}"
        return response
    
    # Si la solicitud no es POST (por ejemplo, GET), simplemente renderiza la plantilla
    conexion = mysql.connect()
    cursor = conexion.cursor()

    # Obtén los datos de conexión_etiqueta
    cursor.execute("SELECT * FROM `conexión_etiqueta`")
    conexión_etiqueta = cursor.fetchall()

    # Obtén los datos de datosa
    cursor.execute("SELECT * FROM `datosa`")
    datosa = cursor.fetchall()

    # Obtén los datos de historial_movimientos_vacas
    cursor.execute("SELECT * FROM `historial_movimientos_vacas`")
    movimientos_vacas = cursor.fetchall()

    conexion.close()

    return render_template('admin/descargar_datos.html',Npag="Descarga",título="Descarga de Datos", conexión_etiqueta=conexión_etiqueta, datosa=datosa, movimientos_vacas=movimientos_vacas)

@app.route('/admin/conexión')
def admin_conexión():
    if not 'login' in session:
        return redirect("/admin/login")
    conexion=mysql.connect()
    cursor=conexion.cursor()
     # Obtén los datos de historyceres
    cursor.execute("SELECT `ID Etiqueta` FROM `historyceres`")
    etiquetascox = cursor.fetchall()
    # Obtén los datos de datosa
    cursor.execute("SELECT * FROM `conexión_etiqueta`")
    conexión_etiqueta=cursor.fetchall()
    conexion.commit()
    conexion.close()
    print (conexión_etiqueta)
    return render_template('admin/conexion.html',conexión_etiqueta=conexión_etiqueta, etiquetascox=etiquetascox)

@app.route('/admin/conexión/guardar', methods=['post'])
def admin_conexión_guardar():
    if not 'login' in session:
        return redirect("/admin/login")
    _etiquetacox=request.form['txtideconexion']
    _tipo=request.form['tipoSensor']
    _Nsensor=request.form['txtNombre']
    _URLsensor=request.form['txtDirección']
    _rfid=request.form['txtRFID']
    sql="INSERT INTO `conexión_etiqueta` (`ID Etiqueta`, `Tipo de Sensor`, `Nombre De Sensor`, `URL Sensor`, `RFID`) VALUES (%s,%s,%s,%s,%s);"
    datos= (_etiquetacox,_tipo,_Nsensor,_URLsensor,_rfid)
    conexion= mysql.connect()
    cursor=conexion.cursor()
    cursor.execute(sql,datos)
    conexion.commit()
    print(_etiquetacox)
    print(_tipo)
    print(_Nsensor)
    print(_URLsensor)
    print(_rfid)
    return redirect('/admin/conexión')

@app.route('/admin/conexión/borrar', methods=['post'])
def admin_conexión_borrar():
    if not 'login' in session:
        return redirect("/admin/login")
    _ids=request.form['txtIDS']
    print(_ids)
    conexion=mysql.connect()
    cursor=conexion.cursor()
    cursor.execute("SELECT `ID Etiqueta` FROM `conexión_etiqueta` WHERE  `ID Etiqueta`=%s",(_ids))
    etiqueta=cursor.fetchall()
    conexion.commit()
    print (etiqueta)
    conexion=mysql.connect()
    cursor=conexion.cursor()
    cursor.execute("DELETE  FROM `conexión_etiqueta` WHERE  `ID Etiqueta`=%s",(_ids))
    conexion.commit()
    return redirect('/admin/conexión')

@app.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)
if  __name__ == '__main__':
    app.run(debug=True)