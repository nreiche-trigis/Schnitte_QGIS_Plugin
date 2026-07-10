import processing
from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsField, QgsProperty
from qgis.PyQt.QtCore import QVariant

def layout_crossing_circles(layer_allpoints, layoutparams_dict):

    crs = layer_allpoints.crs().authid()
    result_layer = QgsVectorLayer(f'Point?crs={crs}', 'crossing_circles_layout', 'memory')
    result_layer.dataProvider().addAttributes(layer_allpoints.fields())
    result_layer.dataProvider().addAttributes([
        QgsField('label_role', QVariant.String),
        QgsField('label',      QVariant.String),
    ])
    result_layer.updateFields()
    
    for feat in layer_allpoints.getFeatures():

        value_distance        = feat['distance']
        value_demheight       = feat['dem_height']
        value_topic           = feat['topic']
        value_offset          = feat['offset']
        value_realz           = feat['realz_height']
        value_crossing        = feat[layoutparams_dict['field_crossing']]
        
        if value_topic == 'crossing' and value_offset is not None:
            
            x_start = layoutparams_dict['value_origin_x'] + (value_distance / layoutparams_dict['value_scalelength'])
            
            #y_start = ((value_realz - value_firstdemheight) / value_scaleheight)  + (layoutparams_dict.layoutparam_y_75p / 1000)
            
            y_start = layoutparams_dict['value_startofsection_y'] + ((value_demheight - layoutparams_dict['value_firstdemheight']) / layoutparams_dict['value_scaleheight']) - ((value_demheight - value_realz) / layoutparams_dict['value_scaleheight'])

            point_feat = QgsFeature(result_layer.fields())
            point_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x_start, y_start)))
            point_feat.setAttributes(feat.attributes() + [None, value_crossing])
            result_layer.dataProvider().addFeature(point_feat)
            
            ####################################################################
            
    result_layer_buffered = processing.run('native:buffer', {
        'INPUT': result_layer,
        'DISTANCE': QgsProperty.fromExpression(f'"{layoutparams_dict["field_diameter"]}" / 2'),
        'SEGMENTS': 1000,
        'END_CAP_STYLE': 0,
        'JOIN_STYLE': 0,
        'MITER_LIMIT': 2,
        'DISSOLVE': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    result_layer_buffered_scaled = processing.run('native:geometrybyexpression', {
        'INPUT': result_layer_buffered,
        'OUTPUT_GEOMETRY': 0,
        'WITH_Z': False,
        'WITH_M': False,
        'EXPRESSION': f'scale($geometry, {1 / layoutparams_dict["value_scalelength"]}, {1 / layoutparams_dict["value_scaleheight"]})',
        'OUTPUT': 'memory:',
    })['OUTPUT']

    result_layer_buffered_scaled_translated = processing.run('native:translategeometry', {
        'INPUT': result_layer_buffered_scaled,
        'DELTA_X': 0,
        'DELTA_Y': QgsProperty.fromExpression(f'-"{layoutparams_dict["field_diameter"]}" / 2 / {layoutparams_dict["value_scaleheight"]}'),
        'DELTA_Z': 0,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    result_layer_buffered_scaled_translated = processing.run('native:removeduplicatevertices', {
        'INPUT': result_layer_buffered_scaled_translated,
        'TOLERANCE': 1e-6,
        'USE_Z_VALUE': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    return result_layer_buffered_scaled_translated