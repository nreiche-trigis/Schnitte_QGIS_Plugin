from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsField
from qgis.PyQt.QtCore import QVariant


def layout_coarse(layer_points, layoutparams_dict):

    # Constant layout parameters, pulled out of the loop once.
    origin_x         = layoutparams_dict['value_table_origin_x']
    origin_y         = layoutparams_dict['value_table_origin_y']
    scalelength      = layoutparams_dict['value_scalelength']
    scaleheight      = layoutparams_dict['value_scaleheight']
    row_small        = layoutparams_dict['value_table_rowsmall_height']
    row_large        = layoutparams_dict['value_table_rowlarge_height']
    offset_start_y   = layoutparams_dict['value_offsetstart_y']
    offset_end_y     = layoutparams_dict['value_offsetend_y']
    startofsection_y = layoutparams_dict['value_startofsection_y']
    first_demheight  = layoutparams_dict['value_firstdemheight']
    dist_first       = layoutparams_dict['value_distance_firstrealvertex']
    dist_last        = layoutparams_dict['value_distance_lastrealvertex']

    crs = layer_points.crs().authid()
    layer_result = QgsVectorLayer(f'LineString?crs={crs}', 'coarse_layout', 'memory')
    layer_result.dataProvider().addAttributes(layer_points.fields())
    layer_result.dataProvider().addAttributes([
        QgsField('label_role', QVariant.String),
        QgsField('label',      QVariant.String),
    ])
    layer_result.updateFields()

    features = []

    # Build one line segment p1 -> p2 for the given feature and collect it in `features`.
    # label_role/label default to None, but can be set per call to label an individual
    # line block, e.g. add_line(feat, ..., label_role='band_gelaendehoehe', label='12.34').
    def add_line(feat, x1, y1, x2, y2, label_role=None, label=None):
        line_feat = QgsFeature(layer_result.fields())
        line_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x1, y1), QgsPointXY(x2, y2)]))
        line_feat.setAttributes(feat.attributes() + [label_role, label])
        features.append(line_feat)

    for feat in layer_points.getFeatures():

        value_topic            = feat['topic']
        value_offsetting_table = feat['offsetting_table']
        if value_topic != 'coarse' or value_offsetting_table is None:
            continue

        value_distance  = feat['distance']
        value_demheight = feat['dem_height']

        x_offset   = origin_x + value_offsetting_table / scalelength
        x_distance = origin_x + value_distance / scalelength

        # Offset connector (station -> offset position), then the vertical drop to the origin.
        add_line(feat, x_distance, offset_start_y, x_offset, offset_end_y)
        add_line(feat, x_offset,   offset_end_y,   x_offset, origin_y)

        # First (small) table row.
        add_line(feat, x_offset, origin_y, x_offset, origin_y - row_small)

        # Large table row.
        y_top = origin_y - 3 * row_small
        add_line(feat, x_offset, y_top, x_offset, y_top - row_large)

        # Profile tie-in needs the terrain reference; skip it if any value is missing.
        if None in (first_demheight, dist_first, dist_last, value_demheight):
            continue
        dem_y = startofsection_y + (value_demheight - first_demheight) / scaleheight

        # Profile tie-in outside the real profile range -> line up to the terrain height.
        if value_distance < dist_first or value_distance > dist_last:
            add_line(feat, x_distance, dem_y, x_distance, offset_start_y)

        # Profile tie-in inside the real profile range -> upper and lower pipe edge.
        if dist_first <= value_distance <= dist_last:
            value_upperedgeheight = feat['upperedge_height']
            value_loweredgeheight = feat['loweredge_height']
            if value_upperedgeheight is None or value_loweredgeheight is None:
                continue
            upper_y = dem_y - (value_demheight - value_upperedgeheight) / scaleheight
            lower_y = dem_y - (value_demheight - value_loweredgeheight) / scaleheight
            add_line(feat, x_distance, dem_y,   x_distance, upper_y)
            add_line(feat, x_distance, lower_y, x_distance, offset_start_y)

    layer_result.dataProvider().addFeatures(features)
    return layer_result
