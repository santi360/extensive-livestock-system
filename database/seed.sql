-- Datos inventados para desarrollo local. Ninguna persona, correo ni finca es real.
USE sitio;
-- Usuario de prueba: demo@example.com / Demo123!
INSERT INTO usuarios VALUES ('Demo','Usuario','demo@example.com','$2b$12$kOYfedPD9D7.fgBea22v3OAlT0PTgZKqvup7mlxMPbknGUeGTGHV2',NULL,1,'administrador');
INSERT INTO datos_vacas2 VALUES
 ('VACA-001',5.545,-71.955,36.5),
 ('VACA-002',5.546,-71.952,36.8),
 ('VACA-003',5.560,-71.930,36.6);
INSERT INTO historial_movimientos_vacas
 SELECT Id_etiqueta,Latitud,Longitud,Temperatura,NOW() FROM datos_vacas2;
INSERT INTO historyceres
 SELECT Id_etiqueta,NOW(),Latitud,Longitud,5,Temperatura,0.2,'Reposo',12,0.1 FROM datos_vacas2;
INSERT INTO datosa VALUES ('VACA-001','Cebú','2022-03-10',420,'Pasto',0,10.5,'Macho');
INSERT INTO `conexión_etiqueta` VALUES ('VACA-001','Ceres Ranch','Sensor 1','http://sensor.example.com/1','RFID-EJEMPLO-1');
INSERT INTO alerta VALUES (NULL,'Contacto Demo','contacto@example.com','555-0199','555-0199');
