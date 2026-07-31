import processing
from qgis.core import QgsField
from qgis.PyQt.QtCore import QVariant
from .length_2d import length_2d_onepoint
    
def originalvertices(layer_line_fordistcalc,
                     layer_line_disttarget,
                     layer_line_withattr,
                     field_section,
                     fieldvalue_topic):
    
    layer_vertices_disttarget = processing.run('native:extractvertices', {
        'INPUT': layer_line_disttarget,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    fields_to_delete = ['vertex_index', 'vertex_part', 'vertex_part_index', 'distance', 'angle']
    indices_to_delete = [
        layer_vertices_disttarget.fields().indexOf(f)
        for f in fields_to_delete
        if layer_vertices_disttarget.fields().indexOf(f) != -1
    ]
    if indices_to_delete:
        layer_vertices_disttarget.dataProvider().deleteAttributes(indices_to_delete)
        layer_vertices_disttarget.updateFields()
        
    ######################################################################################
    
    layer_vertices_disttarget = processing.run('native:joinbynearest', {
            'INPUT':               layer_vertices_disttarget,
            'INPUT_2':             layer_line_withattr,
            'FIELDS_TO_COPY':      [field_section],
            'DISCARD_NONMATCHING': False,
            'PREFIX':              '_jbn_',
            'NEIGHBORS':           1,
            'MAX_DISTANCE':        0.001,
            'OUTPUT':              'memory:',
        })['OUTPUT']
    
    # The join copies the section field with the PREFIX applied, i.e. as
    # '_jbn_<field_section>'. Rename it to a temporary name for later use.
    section_idx = layer_vertices_disttarget.fields().indexOf('_jbn_' + field_section)
    layer_vertices_disttarget.dataProvider().renameAttributes({section_idx: field_section + '_temp'})
    layer_vertices_disttarget.updateFields()

    # Delete the metadata fields that joinbynearest adds (match count, distance and the
    # feature/nearest coordinates). Depending on the QGIS version the PREFIX may or may not
    # be applied to these fields, so both the plain and the '_jbn_'-prefixed names are covered.
    metadata_names = ['n', 'distance', 'feature_x', 'feature_y', 'nearest_x', 'nearest_y']
    metadata_names += ['_jbn_' + name for name in metadata_names]
    extra_indices = [
        idx for idx in (layer_vertices_disttarget.fields().indexOf(name) for name in metadata_names)
        if idx != -1
    ]
    if extra_indices:
        layer_vertices_disttarget.dataProvider().deleteAttributes(extra_indices)
        layer_vertices_disttarget.updateFields()
        
    ######################################################################################
    
    layer_vertices_disttarget.dataProvider().addAttributes([
        QgsField('topic',    QVariant.String, len=100),
        QgsField('distance', QVariant.Double, prec=2),
    ])
    layer_vertices_disttarget.updateFields()
        
    topic_idx    = layer_vertices_disttarget.fields().indexOf('topic')
    distance_idx = layer_vertices_disttarget.fields().indexOf('distance')
    layer_vertices_disttarget.dataProvider().changeAttributeValues({
        feat.id(): {
            topic_idx: fieldvalue_topic + '_elongated' if feat[field_section + '_temp'] is None else fieldvalue_topic
        }
        for feat in layer_vertices_disttarget.getFeatures()
    })
        
    first_line = next(layer_line_fordistcalc.getFeatures())
    dist_updates = {}
    for feat in layer_vertices_disttarget.getFeatures():
        dist = length_2d_onepoint(feat, first_line)
        dist_updates[feat.id()] = {distance_idx: dist}
    layer_vertices_disttarget.dataProvider().changeAttributeValues(dist_updates)
    
    ######################################################################################
    
    temp_idx = layer_vertices_disttarget.fields().indexOf(field_section + '_temp')
    layer_vertices_disttarget.dataProvider().deleteAttributes([temp_idx])
    layer_vertices_disttarget.updateFields()
         
    return layer_vertices_disttarget