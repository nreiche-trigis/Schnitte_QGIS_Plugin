import processing
from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsField, QgsProperty
from qgis.PyQt.QtCore import QVariant

def layout_crossing_circles(layer_points, layoutparams_dict):

    crs = layer_points.crs().authid()
    layer_result = QgsVectorLayer(f'Point?crs={crs}', 'crossing_circles_layout', 'memory')
    layer_result.dataProvider().addAttributes(layer_points.fields())
    layer_result.dataProvider().addAttributes([
        QgsField('label_role', QVariant.String),
        QgsField('label',      QVariant.String),
    ])
    layer_result.updateFields()
    
    for feat in layer_points.getFeatures():

        value_distance        = feat['distance']
        value_demheight       = feat['dem_height']
        value_topic           = feat['topic']
        value_offset          = feat['offsetting_labelband']
        value_realz           = feat['realz_height']
        value_crossing        = feat[layoutparams_dict['field_crossing']]
        
        if value_topic == 'crossing' and value_offset is not None:
            
            x_start = layoutparams_dict['value_table_origin_x'] + (value_distance / layoutparams_dict['value_scalelength'])            
            y_start = layoutparams_dict['value_startofsection_y'] + ((value_demheight - layoutparams_dict['value_firstdemheight']) / layoutparams_dict['value_scaleheight']) - ((value_demheight - value_realz) / layoutparams_dict['value_scaleheight'])

            point_feat = QgsFeature(layer_result.fields())
            point_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x_start, y_start)))
            point_feat.setAttributes(feat.attributes() + [None, value_crossing])
            layer_result.dataProvider().addFeature(point_feat)
            
            ####################################################################
            
    layer_result = processing.run('native:buffer', {
        'INPUT': layer_result,
        'DISTANCE': QgsProperty.fromExpression(f'"{layoutparams_dict["field_diameter"]}" / 2'),
        'SEGMENTS': 1000,
        'END_CAP_STYLE': 0,
        'JOIN_STYLE': 0,
        'MITER_LIMIT': 2,
        'DISSOLVE': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    layer_result = processing.run('native:geometrybyexpression', {
        'INPUT': layer_result,
        'OUTPUT_GEOMETRY': 0,
        'WITH_Z': False,
        'WITH_M': False,
        'EXPRESSION': f'scale($geometry, {1 / layoutparams_dict["value_scalelength"]}, {1 / layoutparams_dict["value_scaleheight"]})',
        'OUTPUT': 'memory:',
    })['OUTPUT']

    layer_result = processing.run('native:translategeometry', {
        'INPUT': layer_result,
        'DELTA_X': 0,
        'DELTA_Y': QgsProperty.fromExpression(f'-"{layoutparams_dict["field_diameter"]}" / 2 / {layoutparams_dict["value_scaleheight"]}'),
        'DELTA_Z': 0,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    layer_result = processing.run('native:removeduplicatevertices', {
        'INPUT': layer_result,
        'TOLERANCE': 1e-6,
        'USE_Z_VALUE': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    return layer_result