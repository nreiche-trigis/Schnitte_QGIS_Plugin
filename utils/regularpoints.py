import processing
from qgis.core import QgsField
from qgis.PyQt.QtCore import QVariant
from .length_2d import length_2d_onepoint
    
def regularpoints(layer_line_fordistcalc,
                  layer_line_disttarget,
                  fieldvalue_topic,
                  interval):
    
    layer_regpoints = processing.run('native:pointsalonglines', {
        'INPUT': layer_line_fordistcalc,
        'DISTANCE': interval,
        'START_OFFSET': 0,
        'END_OFFSET': 0,
        'OUTPUT': 'memory:',
    })['OUTPUT']
    
    layer_regpoints.dataProvider().deleteAttributes(list(range(layer_regpoints.fields().count())))
    layer_regpoints.updateFields()
    
    layer_regpoints = processing.run('native:addautoincrementalfield', {
            'INPUT': layer_regpoints,
            'FIELD_NAME': '_order',
            'START': 0,
            'OUTPUT': 'memory:',
        })['OUTPUT']
    
    layer_regpoints = processing.run('native:joinbynearest', {
            'INPUT': layer_regpoints,
            'INPUT_2': layer_line_disttarget,
            'FIELDS_TO_COPY': [],
            'DISCARD_NONMATCHING': False,
            'PREFIX': '',
            'NEIGHBORS': 1,
            'MAX_DISTANCE': 0.01,
            'OUTPUT': 'memory:',
        })['OUTPUT']
    
    layer_regpoints = processing.run('native:orderbyexpression', {
            'INPUT': layer_regpoints,
            'EXPRESSION': '"_order"',
            'ASCENDING': True,
            'NULLS_FIRST': False,
            'OUTPUT': 'memory:',
        })['OUTPUT']
    
    ######################################################################################
    
    fields_to_delete = ['n', 'distance', 'feature_x', 'feature_y', 'nearest_x', 'nearest_y', '_order']
    indices_to_delete = [
        layer_regpoints.fields().indexOf(f)
        for f in fields_to_delete
        if layer_regpoints.fields().indexOf(f) != -1
    ]
    if indices_to_delete:
        layer_regpoints.dataProvider().deleteAttributes(indices_to_delete)
        layer_regpoints.updateFields()
        
    ######################################################################################
    
    layer_regpoints.dataProvider().addAttributes([
        QgsField('topic',    QVariant.String, len=100),
        QgsField('distance', QVariant.Double, prec=4),
    ])
    layer_regpoints.updateFields()
        
    topic_idx    = layer_regpoints.fields().indexOf('topic')
    distance_idx = layer_regpoints.fields().indexOf('distance')
        
    layer_regpoints.dataProvider().changeAttributeValues({
        feat.id(): {topic_idx: fieldvalue_topic}
        for feat in layer_regpoints.getFeatures()
    })
    
    first_line = next(layer_line_fordistcalc.getFeatures())
    dist_updates = {}
    for feat in layer_regpoints.getFeatures():
        dist = length_2d_onepoint(feat, first_line)
        dist_updates[feat.id()] = {distance_idx: dist}
    layer_regpoints.dataProvider().changeAttributeValues(dist_updates)
        
    return layer_regpoints
    
