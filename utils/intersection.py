import processing
from qgis.core import QgsVectorLayer, QgsFeature, QgsField, QgsWkbTypes
from qgis.PyQt.QtCore import QVariant
from .length_2d import length_2d_onepoint

def intersection(layer_line_fordistcalc,
                 layer_line_disttarget,
                 layer_line_inter,
                 fieldvalue_topic):
    
    # Create an empty point layer with all fields of the lines to be intersected
    crs = layer_line_fordistcalc.crs().authid()
    lines_inter_fields = layer_line_inter.fields()
    geom_type = QgsWkbTypes.displayString(layer_line_inter.wkbType())

    layer_result = QgsVectorLayer(f'PointZ?crs={crs}', providerLib='memory')
    layer_result.dataProvider().addAttributes(lines_inter_fields)
    layer_result.updateFields()

    #############################################################################################

    # Iterate over all lines to generate an intersection point; retrieve elevation & field values from the line to be intersected
    for line_feat in layer_line_inter.getFeatures():
        single_line = QgsVectorLayer(f'{geom_type}?crs={crs}', providerLib='memory')
        single_line.dataProvider().addAttributes(lines_inter_fields)
        single_line.updateFields()
        single_line.dataProvider().addFeature(line_feat)

        pts = processing.run('native:lineintersections', {
            'INPUT': layer_line_fordistcalc,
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
            new_feat = QgsFeature(layer_result.fields())
            new_feat.setGeometry(geom_3d)
            for field in lines_inter_fields:
                new_feat[field.name()] = line_feat[field.name()]
            layer_result.dataProvider().addFeature(new_feat)

    #############################################################################################

    if layer_result.featureCount() == 0:
        return layer_result

    #############################################################################################
    
    # Create and calculate the fields "topic" and "distance" using the provided string and the distance calculation formula, respectively
    layer_result.dataProvider().addAttributes([
        QgsField('topic',    QVariant.String, len=100),
        QgsField('distance', QVariant.Double, prec=4),
    ])
    layer_result.updateFields()

    topic_idx    = layer_result.fields().indexOf('topic')
    distance_idx = layer_result.fields().indexOf('distance')

    layer_result.dataProvider().changeAttributeValues({
        feat.id(): {topic_idx: fieldvalue_topic}
        for feat in layer_result.getFeatures()
    })

    first_line = next(layer_line_fordistcalc.getFeatures())
    dist_updates = {}
    for feat in layer_result.getFeatures():
        dist = length_2d_onepoint(feat, first_line)
        dist_updates[feat.id()] = {distance_idx: dist}
    layer_result.dataProvider().changeAttributeValues(dist_updates)

    return layer_result
