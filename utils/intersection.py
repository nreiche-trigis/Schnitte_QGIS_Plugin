import processing
from qgis.core import QgsVectorLayer, QgsFeature, QgsField, QgsWkbTypes
from qgis.PyQt.QtCore import QVariant
from .length_2d import length_2d_onepoint


def intersection(line_fordist, line_disttarget, lines_inter, fieldvalue_topic):
    
    # Create an empty point layer with all fields of the lines to be intersected
    crs = line_fordist.crs().authid()
    lines_inter_fields = lines_inter.fields()
    geom_type = QgsWkbTypes.displayString(lines_inter.wkbType())

    result_layer = QgsVectorLayer(f'PointZ?crs={crs}', 'intersection_points', 'memory')
    result_layer.dataProvider().addAttributes(lines_inter_fields)
    result_layer.updateFields()

    #############################################################################################

    # Iterate over all lines to generate an intersection point; retrieve elevation & field values from the line to be intersected
    for line_feat in lines_inter.getFeatures():
        single_line = QgsVectorLayer(f'{geom_type}?crs={crs}', 'temp', 'memory')
        single_line.dataProvider().addAttributes(lines_inter_fields)
        single_line.updateFields()
        single_line.dataProvider().addFeature(line_feat)

        pts = processing.run('native:lineintersections', {
            'INPUT': line_fordist,
            'INTERSECT': single_line,
            'INPUT_FIELDS': [],
            'INTERSECT_FIELDS': [],
            'OUTPUT': 'memory:',
        })['OUTPUT']

        if pts.featureCount() == 0:
            continue

        line_geom = line_feat.geometry()
        for pt_feat in pts.getFeatures():
            pt_geom = pt_feat.geometry()
            dist = line_geom.lineLocatePoint(pt_geom)
            geom_3d = line_geom.interpolate(dist)
            new_feat = QgsFeature(result_layer.fields())
            new_feat.setGeometry(geom_3d)
            for field in lines_inter_fields:
                new_feat[field.name()] = line_feat[field.name()]
            result_layer.dataProvider().addFeature(new_feat)

    #############################################################################################

    if result_layer.featureCount() == 0:
        return result_layer

    #############################################################################################
    
    # Create and calculate the fields "topic" and "distance" using the provided string and the distance calculation formula, respectively
    result_layer.dataProvider().addAttributes([
        QgsField('topic',    QVariant.String, len=100),
        QgsField('distance', QVariant.Double, prec=2),
    ])
    result_layer.updateFields()

    topic_idx    = result_layer.fields().indexOf('topic')
    distance_idx = result_layer.fields().indexOf('distance')

    result_layer.dataProvider().changeAttributeValues({
        feat.id(): {topic_idx: fieldvalue_topic}
        for feat in result_layer.getFeatures()
    })

    first_line = next(line_fordist.getFeatures())
    dist_updates = {}
    for feat in result_layer.getFeatures():
        dist = length_2d_onepoint(feat, first_line)
        dist_updates[feat.id()] = {distance_idx: dist}
    result_layer.dataProvider().changeAttributeValues(dist_updates)

    return result_layer
