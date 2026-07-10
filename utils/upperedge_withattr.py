import processing
from qgis.core import QgsVectorLayer, QgsWkbTypes, QgsPoint, QgsGeometry


def upperedge_withattr(lines_noattr, lines_withattr, field_section):
    
    vertices_noattr = processing.run('native:extractvertices', {
        'INPUT': lines_noattr,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    vertices_noattr.dataProvider().deleteAttributes(list(range(vertices_noattr.fields().count())))
    vertices_noattr.updateFields()
    
    #############################################################################

    vertices_noattr = processing.run('native:addautoincrementalfield', {
        'INPUT': vertices_noattr,
        'FIELD_NAME': '_order',
        'START': 0,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    vertices_joined = processing.run('native:joinattributesbylocation', {
        'INPUT': vertices_noattr,
        'PREDICATE': [0],
        'JOIN': lines_withattr,
        'JOIN_FIELDS': [],
        'METHOD': 0,
        'DISCARD_NONMATCHING': False,
        'PREFIX': '',
        'OUTPUT': 'memory:',
    })['OUTPUT']

    vertices_joined = processing.run('native:orderbyexpression', {
        'INPUT': vertices_joined,
        'EXPRESSION': '"_order"',
        'ASCENDING': True,
        'NULLS_FIRST': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    #############################################################################
    
    feats = list(vertices_joined.getFeatures())
    fields = vertices_joined.fields()
    all_field_indices = {f.name(): fields.indexOf(f.name()) for f in fields}

    def all_null(feat):
        return all(feat[name] is None for name in all_field_indices if name != '_order')

    def inherit_attrs(target_feat, source_feat):
        vertices_joined.dataProvider().changeAttributeValues({
            target_feat.id(): {idx: source_feat[name] for name, idx in all_field_indices.items()}
        })

    if all_null(feats[0]):
        inherit_attrs(feats[0], feats[1])
    if all_null(feats[-1]):
        inherit_attrs(feats[-1], feats[-2])
        
    #############################################################################

    lines_result = processing.run('native:pointstopath', {
        'INPUT': vertices_joined,
        'ORDER_EXPRESSION': '"_order"',
        'GROUP_EXPRESSION': f'"{field_section}"',
        'OUTPUT': 'memory:',
    })['OUTPUT']

    lines_result = processing.run('native:orderbyexpression', {
        'INPUT': lines_result,
        'EXPRESSION': '"begin"',
        'ASCENDING': True,
        'NULLS_FIRST': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    lines_result.dataProvider().deleteAttributes(list(range(lines_result.fields().count())))
    lines_result.updateFields()

    lines_result = processing.run('native:joinattributesbylocation', {
        'INPUT': lines_result,
        'PREDICATE': [0],
        'JOIN': lines_withattr,
        'JOIN_FIELDS': [],
        'METHOD': 2,
        'DISCARD_NONMATCHING': False,
        'PREFIX': '',
        'OUTPUT': 'memory:',
    })['OUTPUT']

    return lines_result
