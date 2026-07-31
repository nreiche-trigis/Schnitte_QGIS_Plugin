import processing
from qgis.core import QgsVectorLayer, QgsWkbTypes, QgsPoint, QgsGeometry

def upperedge(layer_line_noattr, layer_line_withattr, field_section):
              
    layer_vertices_noattr = processing.run('native:extractvertices', {
        'INPUT': layer_line_noattr,
        'OUTPUT': 'memory:',
    })['OUTPUT']         
              
    layer_vertices_noattr.dataProvider().deleteAttributes(list(range(layer_vertices_noattr.fields().count())))
    layer_vertices_noattr.updateFields()  
    
    #############################################################################
    
    layer_vertices_noattr = processing.run('native:addautoincrementalfield', {
            'INPUT': layer_vertices_noattr,
            'FIELD_NAME': '_order',
            'START': 0,
            'OUTPUT': 'memory:',
        })['OUTPUT']
    
    layer_vertices_joined = processing.run('native:joinattributesbylocation', {
            'INPUT': layer_vertices_noattr,
            'PREDICATE': [0],
            'JOIN': layer_line_withattr,
            'JOIN_FIELDS': [],
            # METHOD = 0 -> "Create separate feature for each matching feature" (one-to-many).
            # For every input vertex, one output feature is emitted PER matching JOIN line:
            #   - a vertex lying on N source lines (e.g. a shared point where two sections
            #     meet) produces N copies, each carrying the attributes of one of those lines;
            #   - a vertex on exactly one line produces a single, normally attributed feature;
            #   - a vertex on no line still produces one feature (because DISCARD_NONMATCHING
            #     is False), but with all joined attributes set to NULL.
            # Alternatives would be 1 = first matching feature only, or 2 = feature with the
            # largest overlap only (both one-to-one, i.e. never duplicating the vertex).
            'METHOD': 0,
            'DISCARD_NONMATCHING': False,
            'PREFIX': '',
            'OUTPUT': 'memory:',
        })['OUTPUT']
    
    layer_vertices_joined = processing.run('native:orderbyexpression', {
            'INPUT': layer_vertices_joined,
            'EXPRESSION': '"_order"',
            'ASCENDING': True,
            'NULLS_FIRST': False,
            'OUTPUT': 'memory:',
        })['OUTPUT']
    
    #############################################################################
    
    # Fill attribute gaps left by the spatial join: some vertices (typically the
    # outermost ones, which extend beyond the attributed source lines) received no
    # match and carry only NULL values. Each such vertex inherits the attributes of
    # the nearest attributed vertex in the point sequence.

    # Snapshot of all vertices in order, plus a name -> field-index lookup so we can
    # read values by name and write them back by index.
    feats = list(layer_vertices_joined.getFeatures())
    fields = layer_vertices_joined.fields()
    all_field_indices = {f.name(): fields.indexOf(f.name()) for f in fields}

    # A vertex counts as "empty" when every attribute except the ordering helper
    # '_order' is NULL, i.e. the spatial join produced no match for it.
    def all_null(feat):
        return all(feat[name] is None for name in all_field_indices if name != '_order')

    # Copy all attribute values from source to target. '_order' is deliberately
    # excluded so the target keeps its own position in the sequence.
    def inherit_attrs(target_feat, source_feat):
        layer_vertices_joined.dataProvider().changeAttributeValues({
            target_feat.id(): {idx: source_feat[name] for name, idx in all_field_indices.items() if name != '_order'}
        })

    # Capture the empty/non-empty state once, up front. Later inheritance writes only
    # to the provider, not to these in-memory feature copies, so both the choice of
    # source vertices and the inherited values always reflect the original state -
    # inheritance never cascades from an already-filled vertex.
    null_flags = [all_null(feat) for feat in feats]

    for i, feat in enumerate(feats):
        if not null_flags[i]:
            continue
        # Search outward for the nearest attributed vertex, growing the distance d
        # step by step. At an equal distance the previous vertex (earlier in the
        # layer order) is checked first and therefore wins the tie.
        source_feat = None
        for d in range(1, len(feats)):
            prev_i = i - d
            next_i = i + d
            if prev_i >= 0 and not null_flags[prev_i]:
                source_feat = feats[prev_i]
                break
            if next_i < len(feats) and not null_flags[next_i]:
                source_feat = feats[next_i]
                break
        # source_feat stays None only if every vertex is empty; then nothing is copied.
        if source_feat is not None:
            inherit_attrs(feat, source_feat)
            
    #############################################################################
    
    layer_line_fromvertices = processing.run('native:pointstopath', {
            'INPUT': layer_vertices_joined,
            'ORDER_EXPRESSION': '"_order"',
            'GROUP_EXPRESSION': f'"{field_section}"',
            'OUTPUT': 'memory:',
        })['OUTPUT']
    
    layer_line_fromvertices = processing.run('native:orderbyexpression', {
            'INPUT': layer_line_fromvertices,
            'EXPRESSION': '"begin"',
            'ASCENDING': True,
            'NULLS_FIRST': False,
            'OUTPUT': 'memory:',
        })['OUTPUT']
    
    layer_line_fromvertices.dataProvider().deleteAttributes(list(range(layer_line_fromvertices.fields().count())))
    layer_line_fromvertices.updateFields()
    
    layer_line_result = processing.run('native:joinattributesbylocation', {
            'INPUT': layer_line_fromvertices,
            'PREDICATE': [0],
            'JOIN': layer_line_withattr,
            'JOIN_FIELDS': [],
            # METHOD = 2 -> "Take attributes of the feature with the largest overlap only"
            # (one-to-one). For every input line exactly ONE output feature is produced: it
            # keeps the attributes of the single JOIN line it shares the greatest overlap with.
            #   - a line overlapping several source lines is NOT duplicated; only the source
            #     with the largest shared extent wins;
            #   - a line overlapping none still yields one feature (DISCARD_NONMATCHING is
            #     False), but with all joined attributes set to NULL.
            # Contrast with 0 = separate feature per match (one-to-many, duplicates the input),
            # or 1 = first matching feature only (one-to-one, but order-dependent, not overlap).
            'METHOD': 2,
            'DISCARD_NONMATCHING': False,
            'PREFIX': '',
            'OUTPUT': 'memory:',
        })['OUTPUT']

    return layer_line_result
