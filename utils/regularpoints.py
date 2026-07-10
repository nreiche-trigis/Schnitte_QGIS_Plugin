import processing
from qgis.core import QgsField
from qgis.PyQt.QtCore import QVariant
from .length_2d import length_2d_onepoint

def regularpoints(line_fordist, line_disttarget, fieldvalue_topic, interval):
    
    regular_points = processing.run('native:pointsalonglines', {
        'INPUT': line_fordist,
        'DISTANCE': interval,
        'START_OFFSET': 0,
        'END_OFFSET': 0,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    regular_points.dataProvider().deleteAttributes(list(range(regular_points.fields().count())))
    regular_points.updateFields()

    regular_points = processing.run('native:addautoincrementalfield', {
        'INPUT': regular_points,
        'FIELD_NAME': '_order',
        'START': 0,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    regular_points = processing.run('native:joinbynearest', {
        'INPUT': regular_points,
        'INPUT_2': line_disttarget,
        'FIELDS_TO_COPY': [],
        'DISCARD_NONMATCHING': False,
        'PREFIX': '',
        'NEIGHBORS': 1,
        'MAX_DISTANCE': 0.01,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    regular_points = processing.run('native:orderbyexpression', {
        'INPUT': regular_points,
        'EXPRESSION': '"_order"',
        'ASCENDING': True,
        'NULLS_FIRST': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    fields_to_delete = ['n', 'distance', 'feature_x', 'feature_y', 'nearest_x', 'nearest_y', '_order']
    indices_to_delete = [
        regular_points.fields().indexOf(f)
        for f in fields_to_delete
        if regular_points.fields().indexOf(f) != -1
    ]
    if indices_to_delete:
        regular_points.dataProvider().deleteAttributes(indices_to_delete)
        regular_points.updateFields()
        
    regular_points.dataProvider().addAttributes([
        QgsField('topic',    QVariant.String, len=100),
        QgsField('distance', QVariant.Double, prec=2),
    ])
    regular_points.updateFields()
    
    topic_idx    = regular_points.fields().indexOf('topic')
    distance_idx = regular_points.fields().indexOf('distance')
    
    regular_points.dataProvider().changeAttributeValues({
        feat.id(): {topic_idx: fieldvalue_topic}
        for feat in regular_points.getFeatures()
    })

    first_line = next(line_fordist.getFeatures())
    dist_updates = {}
    for feat in regular_points.getFeatures():
        dist = length_2d_onepoint(feat, first_line)
        dist_updates[feat.id()] = {distance_idx: dist}
    regular_points.dataProvider().changeAttributeValues(dist_updates)
    
    return regular_points
    
    
