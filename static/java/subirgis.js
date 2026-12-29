    var map = L.map('map').setView([4.639386,-74.082412],6)
	var osm= L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);
// selección de lugar  
document.getElementById('select-location').addEventListener('change',function(e){
    let coords = e.target.value.split(",");
    map.flyTo(coords,13);
})
// Crear el minimapa
var miniMap = new L.Control.MiniMap(L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png'), {
    toggleDisplay: true,  // Agregar un botón para mostrar/ocultar el minimapa
    minimized: false,     // El minimapa estará expandido por defecto
}).addTo(map);
// Crear y agregar la escala imperial
L.control.scale({ imperial: false }).addTo(map);
// Datos GeoJSON
var geoJsonDataPolygon = {
    "type": "FeatureCollection",
    "features": [
      {
        "type": "Feature",
        "properties": {},
        "geometry": {
          "coordinates": [
            [
              [
                -71.96450792333299,
                5.538133599035121
              ],
              [
                -71.95785529200131,
                5.534405240267234
              ],
              [
                -71.94186816835185,
                5.54696613675435
              ],
              [
                -71.9421944821272,
                5.547550740290348
              ],
              [
                -71.94281786912659,
                5.548178734686318
              ],
              [
                -71.9429708845088,
                5.549055550457767
              ],
              [
                -71.94361063889542,
                5.549585907617684
              ],
              [
                -71.94488751983336,
                5.5502259598874
              ],
              [
                -71.94844680385728,
                5.551126478384306
              ],
              [
                -71.94868506078039,
                5.551269346498942
              ],
              [
                -71.95139702126001,
                5.551909175499262
              ],
              [
                -71.95822461784128,
                5.553589675429138
              ],
              [
                -71.95823271796635,
                5.553425236450566
              ],
              [
                -71.95867367152194,
                5.551704533926881
              ],
              [
                -71.95908145324451,
                5.550220008169959
              ],
              [
                -71.95938137149446,
                5.548339790255441
              ],
              [
                -71.95971963050857,
                5.545706554293887
              ],
              [
                -71.96086597778256,
                5.545625990484951
              ],
              [
                -71.96160704814348,
                5.545273186002661
              ],
              [
                -71.96273204316256,
                5.545302248544318
              ],
              [
                -71.96362943851271,
                5.543366499610529
              ],
              [
                -71.96369520479777,
                5.543174343094365
              ],
              [
                -71.96436049873817,
                5.542659012464029
              ],
              [
                -71.96440588789922,
                5.541569413223756
              ],
              [
                -71.96439694349696,
                5.540942289188451
              ],
              [
                -71.96436117573849,
                5.54035731033234
              ],
              [
                -71.96435181796987,
                5.540042940150514
              ],
              [
                -71.9644268420187,
                5.539280557122738
              ],
              [
                -71.96450792333299,
                5.538133599035121
              ]
            ]
          ],
          "type": "Polygon"
        }
      }
    ]
  };
  
  // Crear una capa GeoJSON para el polígono y agregarla al mapa
  L.geoJSON(geoJsonDataPolygon).addTo(map);
	var style = {
            color: 'red',
            opacity: 1.0,
            fillOpacity: 1.0,
            weight: 2,
            clickable: false
        };
	L.Control.FileLayerLoad.LABEL = '<img class="icon" src="/static/imag/40_122677.svg" alt="file icon"/>';
	 var control = L.Control.fileLayerLoad({
	    
        layer: L.geoJson,
        
        layerOptions: {
                style: style,
                pointToLayer: function (data, latlng) {
                    return L.circleMarker(
                        latlng,
                        { style: style }
                    );
                }
            },
       
        addToMap: true,
        
        fileSizeLimit: 28562,
       
        formats: [
            '.geojson',
            '.gpx',
            '.kml'
        ]
    }).addTo(map);

	var baseMaps = {
    "OSM": osm,
    };

    var overlayMaps = {
   };

    var layerswitcher= L.control.layers(baseMaps, overlayMaps,{collapsed:false}).addTo(map);

	
    control.loader.on('data:loaded', function (event) {   
      layerswitcher.addOverlay(event.layer, event.filename);
    });

  
    control.loader.on('data:error', function (error) {
       alert(error.error.message);
    });


// // Hacer una solicitud AJAX para obtener las ubicaciones de las vacas
var cowsLayer = null;
var addedToOverlay = false;

function obtenerDatos() {
    fetch('/admin/ubicaciones_vacas')
        .then(response => response.json())
        .then(data => {
          if (cowsLayer) {
            map.removeLayer(cowsLayer);

            if (addedToOverlay) {
              layerswitcher.removeLayer(cowsLayer);
              addedToOverlay = false;
            }
          }
          
          cowsLayer = L.geoJSON(data, {
            pointToLayer: function (feature, latlng) {
                 // Las coordenadas en formato GeoJSON ya están en el orden correcto [longitud, latitud]
                 var marker = L.marker(latlng);
 
                 // Agregar una propiedad personalizada al marcador con el ID y la temperatura
                 marker.feature = {
                     properties: {
                         ID: feature.properties['Id etiqueta'],
                         Temperatura: feature.properties['Temperatura']
                     }
                 };
 
                 // Crear contenido personalizado para el cuadro de información
                 var popupContent = '<div>ID etiqueta: ' + marker.feature.properties.ID + '</div>';
                 popupContent += '<div>Temperatura: ' + marker.feature.properties.Temperatura + '</div>';
                 // Agregar un cuadro de información al marcador
                 marker.bindPopup(popupContent);
 
                 return marker;
             }
         }).addTo(map);

         layerswitcher.addOverlay(cowsLayer, 'Ubicaciones de Vacas');
          addedToOverlay = true;
 
        })
        .catch(error => console.error('Error al obtener datos:', error));
}setInterval(obtenerDatos, 9000);

obtenerDatos();

  
	