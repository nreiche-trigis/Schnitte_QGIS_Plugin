from qgis.core import (
    QgsField,
    QgsExpression, QgsExpressionContext, QgsExpressionContextUtils,
)
from qgis.PyQt.QtCore import QVariant
from .calculation_offsets.distancelist import DistanceList

def offsetting(layer_points, layoutparams_dict, value_offsetting_sql_table, value_offsetting_sql_labelband):

    # Pull the reference values from the layout parameter dict:
    #   maxdistance = total length/end station of the profile (target range of the offset distribution),
    #   minspace    = required minimum spacing between offsets in length units,
    #   value_offsetalgo = the redistribution strategy chosen in the dialog.
    maxdistance      = layoutparams_dict['value_maxdistance']
    minspace         = layoutparams_dict['value_offset_minspace']
    value_offsetalgo = layoutparams_dict['value_offsetalgo']

    ##################################################################################

    # Collect the ids of every feature that satisfies the given QGIS/SQL expression.
    # The layer scope is attached to the context so aggregate functions (minimum/maximum/...)
    # can evaluate over the whole layer.
    def _select_ids(expression):
        expr = QgsExpression(expression)
        ctx = QgsExpressionContext()
        ctx.appendScopes(QgsExpressionContextUtils.globalProjectLayerScopes(layer_points))
        ids = set()
        for feat in layer_points.getFeatures():
            ctx.setFeature(feat)
            if expr.evaluate(ctx):
                ids.add(feat.id())
        return ids

    ##################################################################################

    # Offset one group in place: select the points matching `expression`, remap their real
    # "distance" values onto [0, maxdistance] with the chosen strategy, and write the result
    # into `field_name` (rounded to 4 decimals). The target field is always created, so it
    # exists even when nothing matches (all NULL in that case).
    #
    # The two groups are fully independent: they are selected and offset separately and write
    # to separate fields on the SAME layer. A point matched by both expressions therefore
    # receives a value in both fields; a point matched by neither stays NULL in both.
    def _apply_offset(expression, field_name):
        ids = _select_ids(expression)
        # Features of this group, kept in the layer's natural (incoming) order so the offset
        # distribution is deterministic and matches the point sequence.
        group_feats = [feat for feat in layer_points.getFeatures() if feat.id() in ids]

        layer_points.dataProvider().addAttributes([QgsField(field_name, QVariant.Double, prec=4)])
        layer_points.updateFields()
        field_idx = layer_points.fields().indexOf(field_name)

        if not group_feats:
            return

        list_distances = DistanceList(feat['distance'] for feat in group_feats)

        if value_offsetalgo == 'Min-Gap Spacing':
            list_offsets = list_distances.mingapspacing(maxdistance, minspace, anchor_ends=True)
        else:
            list_offsets = list_distances.uniformlinearspacing(maxdistance, anchor_ends=True)

        layer_points.dataProvider().changeAttributeValues({
            feat.id(): {field_idx: round(list_offsets[i], 4)}
            for i, feat in enumerate(group_feats)
        })

    # value_offsetting_sql_table     -> field "offsetting_table"
    # value_offsetting_sql_labelband -> field "offsetting_labelband"
    _apply_offset(value_offsetting_sql_table,     'offsetting_table')
    _apply_offset(value_offsetting_sql_labelband, 'offsetting_labelband')

    return layer_points
