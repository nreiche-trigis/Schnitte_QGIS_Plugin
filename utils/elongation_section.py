import processing
from qgis.core import QgsVectorLayer, QgsWkbTypes, QgsFeature, QgsLineString, QgsGeometry

def elongation_section(line_layer, polygon_layer):
    
    value_extent = polygon_layer.extent()
    value_length = value_extent.width()
    value_height = value_extent.height()
    value_dominant = max(value_length, value_height)

    geom_type = QgsWkbTypes.displayString(line_layer.wkbType())
    crs = line_layer.crs().authid()

    result_layer = QgsVectorLayer(f'{geom_type}?crs={crs}', 'elongated_lines', 'memory')

    for feature in line_layer.getFeatures():
        single_line = QgsVectorLayer(f'{geom_type}?crs={crs}', 'temp', 'memory')
        single_line.dataProvider().addFeature(feature)

        extended = processing.run('native:extendlines', {
            'INPUT': single_line,
            'START_DISTANCE': value_dominant * 5,
            'END_DISTANCE': value_dominant * 5,
            'OUTPUT': 'memory:',
        })['OUTPUT']

        vertices_original = processing.run('native:extractvertices', {
            'INPUT': single_line,
            'OUTPUT': 'memory:',
        })['OUTPUT']

        vertices_extended = processing.run('native:extractvertices', {
            'INPUT': extended,
            'OUTPUT': 'memory:',
        })['OUTPUT']

        orig_feats = list(vertices_original.getFeatures())
        ext_feats = list(vertices_extended.getFeatures())

        ordered_geoms = (
            [ext_feats[0].geometry()]
            + [orig_feats[0].geometry()]
            + [f.geometry() for f in ext_feats[1:-1]]
            + [orig_feats[-1].geometry()]
            + [ext_feats[-1].geometry()]
        )

        vertices_combined = QgsVectorLayer(f'Point?crs={crs}', 'vertices_combined', 'memory')
        new_feats = []
        for geom in ordered_geoms:
            f = QgsFeature()
            f.setGeometry(geom)
            new_feats.append(f)
        vertices_combined.dataProvider().addFeatures(new_feats)

        line_geom = QgsGeometry(QgsLineString([g.constGet().clone() for g in ordered_geoms]))
        line_feat = QgsFeature()
        line_feat.setGeometry(line_geom)
        result_layer.dataProvider().addFeature(line_feat)

    result_layer = processing.run('native:clip', {
        'INPUT': result_layer,
        'OVERLAY': polygon_layer,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    result_layer = processing.run('native:multiparttosingleparts', {
        'INPUT': result_layer,
        'OUTPUT': 'memory:',
    })['OUTPUT']
    result_layer.setName('elongated_lines')

    return result_layer
