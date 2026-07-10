import processing
from qgis.core import QgsField
from qgis.PyQt.QtCore import QVariant


def heightsampling(points, raster, line_fordist, line_disttarget, attr):
    
    # Retrieve the elevation from the raster; round the target field
    points = processing.run('native:rastersampling', {
        'INPUT': points,
        'RASTERCOPY': raster,
        'COLUMN_PREFIX': '_dem_',
        'OUTPUT': 'memory:',
    })['OUTPUT']

    field_idx = points.fields().indexOf('_dem_1')
    points.dataProvider().renameAttributes({field_idx: 'dem_height'})
    points.updateFields()

    dem_idx = points.fields().indexOf('dem_height')
    updates = {
        feat.id(): {dem_idx: round(feat['dem_height'], 2)}
        for feat in points.getFeatures()
        if feat['dem_height'] is not None
    }
    points.dataProvider().changeAttributeValues(updates)
    
    #################################################################################

    # Adjust the elevation of the points to the original upper edge
    points.dataProvider().addAttributes([QgsField('upperedge_height', QVariant.Double, prec=2)])
    points.updateFields()
    upperedge_idx = points.fields().indexOf('upperedge_height')

    line_fordist_feats = list(line_fordist.getFeatures())
    upperedge_updates = {}
    for feat in points.getFeatures():
        pt_geom = feat.geometry()
        nearest_line = min(line_fordist_feats, key=lambda f: f.geometry().distance(pt_geom))
        line_geom = nearest_line.geometry()
        dist = line_geom.lineLocatePoint(pt_geom)
        z = line_geom.interpolate(dist).constGet().z()
        upperedge_updates[feat.id()] = {upperedge_idx: round(z, 2)}
    points.dataProvider().changeAttributeValues(upperedge_updates)
    
    #################################################################################

    # Retrieve the non-spatial attributes from the intersection lines that carry attributes
    points = processing.run('native:joinbynearest', {
        'INPUT': points,
        'INPUT_2': line_disttarget,
        'FIELDS_TO_COPY': [attr],
        'DISCARD_NONMATCHING': False,
        'PREFIX': 'temp_',
        'NEIGHBORS': 2,
        'MAX_DISTANCE': 0.001,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    fields_to_delete = ['n', 'distance_2', 'feature_x', 'feature_y', 'nearest_x', 'nearest_y']
    indices_to_delete = [
        points.fields().indexOf(f)
        for f in fields_to_delete
        if points.fields().indexOf(f) != -1
    ]
    if indices_to_delete:
        points.dataProvider().deleteAttributes(indices_to_delete)
        points.updateFields()

    #################################################################################
    
    # Remove vertices with differing values / pipe diameters (required due to "join by nearest" application)
    temp_attr = f'temp_{attr}'
    ids_to_delete = [
        feat.id()
        for feat in points.getFeatures()
        if feat['topic'] == 'vertex' and feat[attr] != feat[temp_attr]
    ]
    if ids_to_delete:
        points.dataProvider().deleteFeatures(ids_to_delete)
        points.updateExtents()

    #################################################################################
    
    # Calculate the "loweredge_height" field as the difference between existing non-spatial attributes
    # Delete the temporary field
    # Sort by distance in ascending order
    points.dataProvider().addAttributes([QgsField('loweredge_height', QVariant.Double, prec=2)])
    points.updateFields()

    loweredge_idx = points.fields().indexOf('loweredge_height')
    upperedge_idx = points.fields().indexOf('upperedge_height')
    loweredge_updates = {
        feat.id(): {loweredge_idx: round(feat['upperedge_height'] - feat[temp_attr], 2)}
        for feat in points.getFeatures()
        if feat['upperedge_height'] is not None and feat[temp_attr] is not None
    }
    points.dataProvider().changeAttributeValues(loweredge_updates)

    temp_idx = points.fields().indexOf(temp_attr)
    if temp_idx != -1:
        points.dataProvider().deleteAttributes([temp_idx])
        points.updateFields()

    #################################################################################

    points.dataProvider().addAttributes([QgsField('realz_height', QVariant.Double, prec=2)])
    points.updateFields()

    realz_idx = points.fields().indexOf('realz_height')
    realz_updates = {
        feat.id(): {realz_idx: round(feat.geometry().constGet().z(), 2)}
        for feat in points.getFeatures()
        if feat.geometry() is not None
    }
    points.dataProvider().changeAttributeValues(realz_updates)

    #################################################################################

    points = processing.run('native:orderbyexpression', {
        'INPUT': points,
        'EXPRESSION': '"distance"',
        'ASCENDING': True,
        'NULLS_FIRST': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    return points
