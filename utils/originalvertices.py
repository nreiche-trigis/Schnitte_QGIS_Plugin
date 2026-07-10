import processing
from qgis.core import QgsField
from qgis.PyQt.QtCore import QVariant
from .length_2d import length_2d_onepoint

def originalvertices(line_fordist, line_disttarget, lines_withattr, field_section, fieldvalue_topic):
    
    vertices_disttarget = processing.run('native:extractvertices', {
        'INPUT': line_disttarget,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    fields_to_delete = ['vertex_index', 'vertex_part', 'vertex_part_index', 'distance', 'angle']
    indices_to_delete = [
        vertices_disttarget.fields().indexOf(f)
        for f in fields_to_delete
        if vertices_disttarget.fields().indexOf(f) != -1
    ]
    if indices_to_delete:
        vertices_disttarget.dataProvider().deleteAttributes(indices_to_delete)
        vertices_disttarget.updateFields()
        
    ######################################################################################

    vertices_disttarget = processing.run('native:joinbynearest', {
        'INPUT':               vertices_disttarget,
        'INPUT_2':             lines_withattr,
        'FIELDS_TO_COPY':      [field_section],
        'DISCARD_NONMATCHING': False,
        'PREFIX':              '_jbn_',
        'NEIGHBORS':           1,
        'MAX_DISTANCE':        0.01,
        'OUTPUT':              'memory:',
    })['OUTPUT']

    # Rename the copied section field; delete joinbynearest metadata fields (_jbn_n, _jbn_distance)
    section_idx = vertices_disttarget.fields().indexOf('_jbn_' + field_section)
    vertices_disttarget.dataProvider().renameAttributes({section_idx: field_section + '_temp'})
    vertices_disttarget.updateFields()

    extra_fields = ['n', 'distance', 'feature_x', 'feature_y', 'nearest_x', 'nearest_y']
    extra_indices = [vertices_disttarget.fields().indexOf(f) for f in extra_fields
                     if vertices_disttarget.fields().indexOf(f) != -1]
    if extra_indices:
        vertices_disttarget.dataProvider().deleteAttributes(extra_indices)
        vertices_disttarget.updateFields()
    
    ######################################################################################
    
    vertices_disttarget.dataProvider().addAttributes([
        QgsField('topic',    QVariant.String, len=100),
        QgsField('distance', QVariant.Double, prec=2),
    ])
    vertices_disttarget.updateFields()
    
    topic_idx    = vertices_disttarget.fields().indexOf('topic')
    distance_idx = vertices_disttarget.fields().indexOf('distance')
    vertices_disttarget.dataProvider().changeAttributeValues({
        feat.id(): {
            topic_idx: fieldvalue_topic + '_elongated' if feat[field_section + '_temp'] is None else fieldvalue_topic
        }
        for feat in vertices_disttarget.getFeatures()
    })
    
    first_line = next(line_fordist.getFeatures())
    dist_updates = {}
    for feat in vertices_disttarget.getFeatures():
        dist = length_2d_onepoint(feat, first_line)
        dist_updates[feat.id()] = {distance_idx: dist}
    vertices_disttarget.dataProvider().changeAttributeValues(dist_updates)

    ######################################################################################

    temp_idx = vertices_disttarget.fields().indexOf(field_section + '_temp')
    vertices_disttarget.dataProvider().deleteAttributes([temp_idx])
    vertices_disttarget.updateFields()
    
    ######################################################################################
    
    return vertices_disttarget
