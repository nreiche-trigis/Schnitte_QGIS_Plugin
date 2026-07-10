import processing
from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY


def layout_loweredge(layer_allpoints, layoutparams_dict):

    crs = layer_allpoints.crs().authid()
    result_layer = QgsVectorLayer(f'Point?crs={crs}', 'result', 'memory')
    result_layer.dataProvider().addAttributes(layer_allpoints.fields())
    result_layer.updateFields()

    for feat in layer_allpoints.getFeatures():

        value_distance        = feat['distance']
        value_demheight       = feat['dem_height']
        value_loweredgeheight = feat['loweredge_height']
        value_topic           = feat['topic']

        ####################################################################

        if (value_topic == 'vertex'):
            
            x_new = layoutparams_dict['value_origin_x'] + (value_distance / layoutparams_dict['value_scalelength'])

            #y_new = ((value_loweredgeheight - value_firstloweredgeheight) / value_scaleheight) + (layoutparams_dict.layoutparam_y_75p / 1000) - ((value_firstdemheight - value_firstloweredgeheight) / value_scaleheight)
            
            y_new = layoutparams_dict['value_startofsection_y'] + ((value_demheight - layoutparams_dict['value_firstdemheight']) / layoutparams_dict['value_scaleheight']) - ((value_demheight - value_loweredgeheight) / layoutparams_dict['value_scaleheight'])

            ####################################################################

            new_feat = QgsFeature(result_layer.fields())
            new_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x_new, y_new)))
            new_feat.setAttributes(feat.attributes())
            result_layer.dataProvider().addFeature(new_feat)

    result_layer = processing.run('native:pointstopath', {
        'INPUT': result_layer,
        'ORDER_EXPRESSION': '"distance"',
        'GROUP_EXPRESSION': f'"{layoutparams_dict['field_section']}"',
        'OUTPUT': 'memory:',
    })['OUTPUT']

    #result_layer = processing.run('native:removeduplicatevertices', {
        #'INPUT': result_layer,
        #'TOLERANCE': 1e-6,
        #'USE_Z_VALUE': False,
        #'OUTPUT': 'memory:',
    #})['OUTPUT']

    result_layer = processing.run('native:fixgeometries', {
        'INPUT': result_layer,
        'METHOD': 1,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    return result_layer