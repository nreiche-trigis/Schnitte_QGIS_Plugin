import processing

def preprocessing_section(layer_line, layer_polygon):
    
    layer_line_clipped = processing.run("native:clip", {
        'INPUT': layer_line,
        'OVERLAY': layer_polygon,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    layer_line_single = processing.run("native:multiparttosingleparts", {
        'INPUT': layer_line_clipped,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    layer_line_diss = processing.run("native:dissolve", {
        'INPUT': layer_line_single,
        'FIELD': [],
        'SEPARATE_DISJOINT': True,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    layer_line_single = processing.run("native:multiparttosingleparts", {
        'INPUT': layer_line_diss,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    layer_line_single.dataProvider().deleteAttributes(
        list(range(layer_line_single.fields().count()))
    )
    layer_line_single.updateFields()

    return layer_line_single
