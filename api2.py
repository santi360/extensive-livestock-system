from flask import Flask, request, jsonify
import mysql.connector
import random
import schedule
import time
# Función para actualizar los datos en la base de datos
app = Flask(__name__)

# Función para actualizar los datos en la base de datos
def actualizar_datos():
    # Conecta a la base de datos
    conn = mysql.connector.connect(
        host="localhost",    # Host de la base de datos (puede ser diferente)
        user="root",   # Usuario de la base de datos
        password="",  # Contraseña de la base de datos
        database="sitio"  # Nombre de la base de datos
    )
    cursor = conn.cursor()

    # Ejemplo de actualización, puedes ajustarlo a tu propia base de datos y tabla
    cursor.execute("SELECT * FROM datos_vacas2")
    data = cursor.fetchall()

    for row in data:
        id_et, latitud, longitud, temp = row

        if (id_et =="323"):
            continue
        else:
            latitud = float(latitud)
            longitud = float(longitud)

            new_latitud = round(latitud + (random.uniform(-5, 5)*0.001),15)
            new_longitud = round(longitud + (random.uniform(-5, 5)*0.001),15)

            new_latitud_str = str(new_latitud)
            new_longitud_str = str(new_longitud)

            # print(id_et,latitud,longitud)
            # print(id_et,new_latitud_str,new_longitud_str)
            # Inserta un nuevo registro en la tabla de historial
            cursor.execute("INSERT INTO historial_movimientos_vacas (Id_etiqueta, Latitud, Longitud, Temperatura, Fecha) VALUES (%s, %s, %s, %s, NOW())",
                           (id_et, new_latitud_str, new_longitud_str, temp))
            conn.commit()
            # Inserta un nuevo registro con las coordenadas actualizadas
            cursor.execute("UPDATE datos_vacas2 SET Latitud = %s, Longitud = %s WHERE Id_etiqueta = %s", (new_latitud_str, new_longitud_str,id_et))


    conn.commit()
    conn.close()

# Programa la actualización cada 5 segundos
schedule.every(9).seconds.do(actualizar_datos)

def ejecutar_actualizacion():
    while True:
        schedule.run_pending()
        time.sleep(1)  # Evita consumir demasiados recursos

if __name__ == '__main__':
    # Ejecuta la actualización de datos en el hilo principal
    ejecutar_actualizacion()
    
    # Ejecuta la API Flask en el hilo principal
    app.run(debug=True)