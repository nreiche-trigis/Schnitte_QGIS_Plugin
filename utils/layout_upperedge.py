import processing
from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY


def layout_upperedge(layer_points, layoutparams_dict):

    # Constant layout parameters, pulled out of the loop once.
    origin_x         = layoutparams_dict['value_table_origin_x']
    scalelength      = layoutparams_dict['value_scalelength']
    scaleheight      = layoutparams_dict['value_scaleheight']
    startofsection_y = layoutparams_dict['value_startofsection_y']
    first_demheight  = layoutparams_dict['value_firstdemheight']
    field_section    = layoutparams_dict['field_section']

    crs = layer_points.crs().authid()
    layer_result = QgsVectorLayer(f'Point?crs={crs}', 'upperedge_layout', 'memory')
    layer_result.dataProvider().addAttributes(layer_points.fields())
    layer_result.updateFields()

    # One point per real vertex (the upper pipe edge), collected for a single batch insert.
    features = []
    for feat in layer_points.getFeatures():
        if feat['topic'] != 'vertex':
            continue

        value_distance        = feat['distance']
        value_demheight       = feat['dem_height']
        value_upperedgeheight = feat['upperedge_height']
        if None in (value_demheight, value_upperedgeheight, first_demheight):
            continue

        dem_y = startofsection_y + (value_demheight - first_demheight) / scaleheight
        x_new = origin_x + value_distance / scalelength
        y_new = dem_y - (value_demheight - value_upperedgeheight) / scaleheight

        point_feat = QgsFeature(layer_result.fields())
        point_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x_new, y_new)))
        point_feat.setAttributes(feat.attributes())
        features.append(point_feat)

    layer_result.dataProvider().addFeatures(features)

    # Connect the points per section into a path (ordered by station), then clean up the geometry.
    layer_result = processing.run('native:pointstopath', {
        'INPUT': layer_result,
        'ORDER_EXPRESSION': '"distance"',
        'GROUP_EXPRESSION': f'"{field_section}"',
        'OUTPUT': 'memory:',
    })['OUTPUT']

    layer_result = processing.run('native:fixgeometries', {
        'INPUT': layer_result,
        'METHOD': 1,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    return layer_result
