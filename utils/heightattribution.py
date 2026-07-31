import processing
from qgis.core import QgsField
from qgis.PyQt.QtCore import QVariant
    
def heightattribution(layer_points,
                      layer_demraster,
                      layer_line_fordistcalc,
                      layer_line_disttarget,
                      field_diameter):
    
    # Retrieve the elevation from the raster
    layer_points = processing.run('native:rastersampling', {
        'INPUT': layer_points,
        'RASTERCOPY': layer_demraster,
        'COLUMN_PREFIX': '_dem_',
        'OUTPUT': 'memory:',
    })['OUTPUT']
    
    field_idx = layer_points.fields().indexOf('_dem_1')
    layer_points.dataProvider().renameAttributes({field_idx: 'dem_height'})
    layer_points.updateFields()
    
    #################################################################################
    
    # Adjust the elevation of the points to the original upper edge
    layer_points.dataProvider().addAttributes([QgsField('upperedge_height', QVariant.Double)])
    layer_points.updateFields()
    upperedge_idx = layer_points.fields().indexOf('upperedge_height')

    line_feats = list(layer_line_fordistcalc.getFeatures())
    upperedge_updates = {}
    for feat in layer_points.getFeatures():
        pt_geom = feat.geometry()
        nearest_line = min(line_feats, key=lambda f: f.geometry().distance(pt_geom))
        line_geom = nearest_line.geometry()
        dist = line_geom.lineLocatePoint(pt_geom)
        z = line_geom.interpolate(dist).constGet().z()
        upperedge_updates[feat.id()] = {upperedge_idx: z}
    layer_points.dataProvider().changeAttributeValues(upperedge_updates)
    
    #################################################################################
    
    # Retrieve the non-spatial attributes from the intersection lines that carry attributes
    layer_points = processing.run('native:joinbynearest', {
            'INPUT': layer_points,
            'INPUT_2': layer_line_disttarget,
            'FIELDS_TO_COPY': [field_diameter],
            'DISCARD_NONMATCHING': False,
            'PREFIX': 'temp_',
            'NEIGHBORS': 2,
            'MAX_DISTANCE': 0.001,
            'OUTPUT': 'memory:',
        })['OUTPUT']
    
    fields_to_delete = ['n', 'distance_2', 'feature_x', 'feature_y', 'nearest_x', 'nearest_y']
    indices_to_delete = [
        layer_points.fields().indexOf(f)
        for f in fields_to_delete
        if layer_points.fields().indexOf(f) != -1
    ]
    if indices_to_delete:
        layer_points.dataProvider().deleteAttributes(indices_to_delete)
        layer_points.updateFields()
    
    #################################################################################
    
    # Remove vertices with differing values / pipe diameters (required due to "join by nearest" application)
    temp_attr = f'temp_{field_diameter}'
    ids_to_delete = [
        feat.id()
        for feat in layer_points.getFeatures()
        if feat['topic'] == 'vertex' and feat[field_diameter] != feat[temp_attr]
    ]
    if ids_to_delete:
        layer_points.dataProvider().deleteFeatures(ids_to_delete)
        layer_points.updateExtents()
        
    #################################################################################
    
    # Calculate the "loweredge_height" field as the difference between existing non-spatial attributes
    # Delete the temporary field
    # Sort by distance in ascending order
    layer_points.dataProvider().addAttributes([QgsField('loweredge_height', QVariant.Double)])
    layer_points.updateFields()

    loweredge_idx = layer_points.fields().indexOf('loweredge_height')
    upperedge_idx = layer_points.fields().indexOf('upperedge_height')
    loweredge_updates = {
        feat.id(): {loweredge_idx: feat['upperedge_height'] - feat[temp_attr]}
        for feat in layer_points.getFeatures()
        if feat['upperedge_height'] is not None and feat[temp_attr] is not None
    }
    layer_points.dataProvider().changeAttributeValues(loweredge_updates)

    temp_idx = layer_points.fields().indexOf(temp_attr)
    if temp_idx != -1:
        layer_points.dataProvider().deleteAttributes([temp_idx])
        layer_points.updateFields()

    #################################################################################

    layer_points.dataProvider().addAttributes([QgsField('realz_height', QVariant.Double)])
    layer_points.updateFields()

    realz_idx = layer_points.fields().indexOf('realz_height')
    realz_updates = {
        feat.id(): {realz_idx: feat.geometry().constGet().z()}
        for feat in layer_points.getFeatures()
        if feat.geometry() is not None
    }
    layer_points.dataProvider().changeAttributeValues(realz_updates)

    #################################################################################

    # Keep only one point per unique combination of all attribute values
    # (drop points that are identical across every attribute field)
    layer_points = processing.run('native:removeduplicatesbyattribute', {
        'INPUT': layer_points,
        'FIELDS': [field.name() for field in layer_points.fields()],
        'OUTPUT': 'memory:',
    })['OUTPUT']

    #################################################################################

    layer_points = processing.run('native:orderbyexpression', {
        'INPUT': layer_points,
        'EXPRESSION': '"distance"',
        'ASCENDING': True,
        'NULLS_FIRST': False,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    return layer_points
