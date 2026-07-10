from qgis.core import QgsField
from qgis.PyQt.QtCore import QVariant

def field_centerdist(points):
    
    # Determine the "distance" value of the first point belonging to the "central" group
    central_dist = next(
        (feat['distance'] for feat in points.getFeatures() if feat['topic'] == 'central'),
        None
    )

    # Create the target field
    points.dataProvider().addAttributes([QgsField('distance_tocentral', QVariant.Double, prec=2)])
    points.updateFields()

    # Calculate the target field as the difference between the constant and the point-specific distance value
    centerdist_idx = points.fields().indexOf('distance_tocentral')
    updates = {
        feat.id(): {centerdist_idx: round(central_dist - feat['distance'], 2)}
        for feat in points.getFeatures()
        if feat['distance'] is not None and central_dist is not None
    }
    points.dataProvider().changeAttributeValues(updates)

    return points
