import processing


def preprocessing_layers(layer_bb,
                         layer_section,
                         layer_crossing,
                         layer_topo,
                         layer_central,
                         fields_to_keep):

    _snap = {'HSPACING': 0.0001, 'VSPACING': 0.0001, 'ZSPACING': 0.0001, 'MSPACING': 0, 'OUTPUT': 'memory:'}
    layer_bb, layer_section, layer_crossing, layer_topo, layer_central = [
        processing.run("native:snappointstogrid", {'INPUT': lyr, **_snap})['OUTPUT']
        for lyr in [layer_bb, layer_section, layer_crossing, layer_topo, layer_central]
    ]

    for _layer in [layer_bb, layer_section, layer_crossing, layer_topo, layer_central]:
        _indices_to_delete = [
            _layer.fields().indexOf(f.name())
            for f in _layer.fields()
            if f.name() not in fields_to_keep
        ]
        if _indices_to_delete:
            _layer.dataProvider().deleteAttributes(_indices_to_delete)
            _layer.updateFields()

    return layer_bb, layer_section, layer_crossing, layer_topo, layer_central
