import processing

def preprocessing_section(line_layer, polygon_layer):
    
    clipped = processing.run("native:clip", {
        'INPUT': line_layer,
        'OVERLAY': polygon_layer,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    single = processing.run("native:multiparttosingleparts", {
        'INPUT': clipped,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    diss = processing.run("native:dissolve", {
        'INPUT': single,
        'FIELD': [],
        'SEPARATE_DISJOINT': True,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    single = processing.run("native:multiparttosingleparts", {
        'INPUT': diss,
        'OUTPUT': 'memory:',
    })['OUTPUT']

    single.dataProvider().deleteAttributes(
        list(range(single.fields().count()))
    )
    single.updateFields()

    return single
