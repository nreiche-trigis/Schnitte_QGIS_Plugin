import processing
from qgis.core import QgsField, QgsVectorLayer, QgsWkbTypes, QgsFeature
from qgis.PyQt.QtCore import QVariant
from .calculation_offsets.distancelist import DistanceList

def field_offset(points, layoutparams_dict, value_offsetalgo):

    # Pull the reference values from the layout parameter dict:
    #   maxdistance = total length/end station of the profile (target range of the offset distribution),
    #   minspace    = required minimum spacing between offsets in length units.
    maxdistance = layoutparams_dict['value_maxdistance']
    minspace = layoutparams_dict['value_offset_minspace']

    # Stamp each feature with a sequential 'counter' value (1..n) reflecting the current
    # iteration order, then sort by it. This captures the incoming point order so it can be
    # restored later, after the layer is split into offset/no-offset parts and merged back.
    points.dataProvider().addAttributes([QgsField('counter', QVariant.Int)])
    points.updateFields()

    counter_idx = points.fields().indexOf('counter')
    points.dataProvider().changeAttributeValues({
        feat.id(): {counter_idx: i + 1}
        for i, feat in enumerate(points.getFeatures())
    })

    points = processing.run('native:orderbyexpression', {
        'INPUT': points,
        'EXPRESSION': '"counter"',
        'ASCENDING': True,
        'NULLS_FIRST': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']
    
    ##################################################################################
    
    # Partition the points into those that keep their real position ("points_nooffset")
    # and those whose position gets redistributed by the offset algorithm ("points_withoffset").
    #
    # Points exempt from offsetting (nooffset):
    #   - all "fine" points (they form the densely sampled reference profile line),
    #   - the first "coarse" point (anchors the start of the coarse series),
    #   - the last "coarse" point, but only if it sits exactly at the profile end (distance == maxdistance).
    # Everything else is subject to offsetting.
    nooffset_ids = {f.id() for f in points.getFeatures() if f['topic'] == 'fine'}

    coarse_feats = [f for f in points.getFeatures() if f['topic'] == 'coarse']
    if coarse_feats:
        nooffset_ids.add(coarse_feats[0].id())
        if coarse_feats[-1]['distance'] == maxdistance:
            nooffset_ids.add(coarse_feats[-1].id())

    # Geometry/schema template used to spin up the two sub-layers below.
    crs = points.crs().authid()
    geom_type = QgsWkbTypes.displayString(points.wkbType())
    fields = points.fields()

    # Build an in-memory layer holding exactly the features whose ids are in feat_ids.
    def _make_layer(feat_ids, name):
        lyr = QgsVectorLayer(f'{geom_type}?crs={crs}', name, 'memory')
        lyr.dataProvider().addAttributes(fields)
        lyr.updateFields()
        feats = [f for f in points.getFeatures() if f.id() in feat_ids]
        lyr.dataProvider().addFeatures(feats)
        return lyr

    # withoffset = all remaining points (complement of the nooffset set).
    withoffset_ids = {f.id() for f in points.getFeatures()} - nooffset_ids
    points_nooffset  = _make_layer(nooffset_ids,  'points_nooffset')
    points_withoffset = _make_layer(withoffset_ids, 'points_withoffset')

    ##################################################################################
    
    # Collect the real "distance" values of the offset-eligible points into a DistanceList
    # (order matches points_withoffset) and remap them onto the range [0, maxdistance]
    # using the strategy the user picked in the dialog. The result, list_offsets, holds the
    # new distance value for each point in the same order. Unknown values fall back to
    # uniform linear spacing.
    list_distances = DistanceList(feat['distance'] for feat in points_withoffset.getFeatures())

    if value_offsetalgo == 'Min-Gap Spacing':
        list_offsets = list_distances.mingapspacing(maxdistance, minspace, anchor_ends=True)
    else:
        list_offsets = list_distances.uniformlinearspacing(maxdistance, anchor_ends=True)
    
    ##################################################################################
    
    # Write the remapped distances back onto the points as a new "offset" attribute.
    # A fresh Double field "offset" is added, then each point receives its value from
    # list_offsets by positional index: enumerate() walks the features in the same order
    # the list was built from, so feature i gets list_offsets[i] (rounded to 2 decimals).
    points_withoffset.dataProvider().addAttributes([QgsField('offset', QVariant.Double, prec=2)])
    points_withoffset.updateFields()

    offset_idx = points_withoffset.fields().indexOf('offset')
    offset_updates = {
        feat.id(): {offset_idx: round(list_offsets[i], 2)}
        for i, feat in enumerate(points_withoffset.getFeatures())
    }
    points_withoffset.dataProvider().changeAttributeValues(offset_updates)

    ##################################################################################
    
    # Recombine the two partitions into a single point layer again. The offset-eligible
    # points now carry the "offset" attribute; the exempt points do not.
    points = processing.run('native:mergevectorlayers', {
        'LAYERS': [points_nooffset, points_withoffset],
        'CRS': None,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    # The merge scrambles the feature order, so sort by "counter" (stamped at the top of the
    # function) to restore the original incoming order of the points.
    points = processing.run('native:orderbyexpression', {
        'INPUT': points,
        'EXPRESSION': '"counter"',
        'ASCENDING': True,
        'NULLS_FIRST': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    # "counter" was only a helper for restoring the order; drop it now that it has served its purpose.
    counter_idx = points.fields().indexOf('counter')
    if counter_idx != -1:
        points.dataProvider().deleteAttributes([counter_idx])
        points.updateFields()

    return points
