import processing
from qgis.core import QgsVectorLayer, QgsWkbTypes, QgsFeature

def elongation_section(layer_line, layer_polygon):
    
    value_extent = layer_polygon.extent()
    value_length = value_extent.width()
    value_height = value_extent.height()
    value_dominant = max(value_length, value_height)
    
    geom_type = QgsWkbTypes.displayString(layer_line.wkbType())
    crs = layer_line.crs().authid()
    
    layer_result = QgsVectorLayer(f'{geom_type}?crs={crs}', providerLib='memory')
    
    for feature in layer_line.getFeatures():
        
        layer_line_single = QgsVectorLayer(f'{geom_type}?crs={crs}', 'temp', 'memory')
        layer_line_single.dataProvider().addFeature(feature)
        
        layer_line_extended = processing.run('native:extendlines', {
            'INPUT': layer_line_single,
            'START_DISTANCE': value_dominant * 5,
            'END_DISTANCE': value_dominant * 5,
            'OUTPUT': 'memory:',
        })['OUTPUT']

        layer_vertices_single = processing.run('native:extractvertices', {
            'INPUT': layer_line_single,
            'OUTPUT': 'memory:',
        })['OUTPUT']

        layer_vertices_extended = processing.run('native:extractvertices', {
            'INPUT': layer_line_extended,
            'OUTPUT': 'memory:',
        })['OUTPUT']
        
        list_vertices_single    = list(layer_vertices_single.getFeatures())
        list_vertices_extended  = list(layer_vertices_extended.getFeatures())
        
        list_vertices_combined = (
            [list_vertices_extended[0].geometry()]
            + [list_vertices_single[0].geometry()]
            + [f.geometry() for f in list_vertices_extended[1:-1]]
            + [list_vertices_single[-1].geometry()]
            + [list_vertices_extended[-1].geometry()]
        )
        
        layer_vertices_combined = QgsVectorLayer(f'Point?crs={crs}', providerLib='memory')
        feats = []
        for vertex in list_vertices_combined:
            f = QgsFeature()
            f.setGeometry(vertex)
            feats.append(f)
        layer_vertices_combined.dataProvider().addFeatures(feats)

        layer_line_extended = processing.run('native:pointstopath', {
            'INPUT': layer_vertices_combined,
            'OUTPUT': 'memory:',
        })['OUTPUT']

        layer_line_extended.dataProvider().deleteAttributes(
            list(range(layer_line_extended.fields().count()))
        )
        layer_line_extended.updateFields()

        layer_result.dataProvider().addFeatures(list(layer_line_extended.getFeatures()))
        
    layer_result = processing.run('native:clip', {
        'INPUT': layer_result,
        'OVERLAY': layer_polygon,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    layer_result = processing.run('native:multiparttosingleparts', {
        'INPUT': layer_result,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    return layer_result
