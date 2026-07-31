from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsField
from qgis.PyQt.QtCore import QVariant


def layout_fixed(layer_points, layoutparams_dict):

    # Constant layout parameters, pulled out of the repeated coordinate maths once.
    origin_x       = layoutparams_dict['value_table_origin_x']
    origin_y       = layoutparams_dict['value_table_origin_y']
    scalelength    = layoutparams_dict['value_scalelength']
    row_small      = layoutparams_dict['value_table_rowsmall_height']
    row_large      = layoutparams_dict['value_table_rowlarge_height']
    labelbox_width = layoutparams_dict['value_table_labelbox_width']
    maxdistance    = layoutparams_dict['value_maxdistance']

    # The table frame is spanned by three x positions and five y positions.
    x_labelbox = origin_x - labelbox_width                # left edge of the label box
    x_origin   = origin_x                                 # table origin / profile start
    x_end      = origin_x + maxdistance / scalelength     # profile end

    # Top edge, the three small rows, then the bottom edge below the large row.
    y_rows = [
        origin_y,
        origin_y - row_small,
        origin_y - 2 * row_small,
        origin_y - 3 * row_small,
        origin_y - 3 * row_small - row_large,
    ]

    crs = layer_points.crs().authid()
    layer_result = QgsVectorLayer(f'LineString?crs={crs}', 'fixed_layout', 'memory')
    layer_result.dataProvider().addAttributes(layer_points.fields())
    layer_result.dataProvider().addAttributes([
        QgsField('label_role', QVariant.String),
        QgsField('label',      QVariant.String),
    ])
    layer_result.updateFields()

    features = []

    # Build one line segment p1 -> p2 and collect it in `features`. Unlike the point-driven
    # layout modules there is no source feature to inherit attributes from, so everything
    # except label_role/label stays NULL. label can be set per call to label an individual
    # line block.
    def add_line(x1, y1, x2, y2, label_role='fixed', label=None):
        line_feat = QgsFeature(layer_result.fields())
        line_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x1, y1), QgsPointXY(x2, y2)]))
        line_feat['label_role'] = label_role
        line_feat['label']      = label
        features.append(line_feat)

    # Row separators across the table body (table origin -> profile end).
    for y in y_rows:
        add_line(x_origin, y, x_end, y)

    # The same separators continued to the left through the label box.
    for y in y_rows:
        add_line(x_labelbox, y, x_origin, y)

    # Vertical borders: left edge of the label box, table origin, profile end.
    for x in (x_labelbox, x_origin, x_end):
        add_line(x, y_rows[0], x, y_rows[-1])

    layer_result.dataProvider().addFeatures(features)
    return layer_result
