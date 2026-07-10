from collections import Counter


def layoutparams(layer_allpoints, 
                 value_scaleheight, 
                 value_scalelength, 
                 value_origin_x, 
                 value_origin_y, 
                 field_section, 
                 field_crossing, 
                 field_diameter,
                 value_table_labelminspace, 
                 value_table_rowheightsmall, 
                 value_table_rowheightlarge,
                 value_table_rowlength):
    """
    Erzeugt das Layout-Parameter-Dictionary.
    """

    layoutparams_dict = {}

    ##############################################################################################################

    # Sämtliche Eingabewerte der Funktion unverändert ins Dict übernehmen,
    # damit sie zusammen mit den abgeleiteten Werten zur Verfügung stehen.
    layoutparams_dict['value_scaleheight']          = value_scaleheight
    layoutparams_dict['value_scalelength']          = value_scalelength
    layoutparams_dict['value_origin_x']             = value_origin_x
    layoutparams_dict['value_origin_y']             = value_origin_y
    
    layoutparams_dict['field_section']              = field_section
    layoutparams_dict['field_crossing']             = field_crossing
    layoutparams_dict['field_diameter']              = field_diameter
    
    layoutparams_dict['value_table_labelminspace']  = value_table_labelminspace
    layoutparams_dict['value_table_rowheightsmall'] = value_table_rowheightsmall
    layoutparams_dict['value_table_rowheightlarge'] = value_table_rowheightlarge
    layoutparams_dict['value_table_rowlength']      = value_table_rowlength

    ##############################################################################################################

    # Distanzwerte des ersten und letzten "echten" Originalstützpunkts bestimmen.
    # topic == 'vertex' filtert die verlängerten Stützpunkte (topic == 'vertex_elongated')
    # heraus, sodass nur die Stützpunkte der ursprünglichen Schnittlinie übrig bleiben.
    # Die Punkte sind bereits nach "distance" aufsteigend sortiert (siehe heightsampling),
    # daher liefern das erste und letzte Feature Beginn- und End-Station des realen Profils.
    vertex_feats = [f for f in layer_allpoints.getFeatures() if f['topic'] == 'vertex']
    layoutparams_dict['value_distance_firstrealvertex'] = vertex_feats[0]['distance']  if vertex_feats else None
    layoutparams_dict['value_distance_lastrealvertex']  = vertex_feats[-1]['distance'] if vertex_feats else None
    
    ##############################################################################################################

    # Häufigsten Abschnittswert (field_section) unter den echten Stützpunkten bestimmen.
    # Über alle "vertex"-Punkte werden die Ausprägungen von field_section gezählt;
    # most_common(1)[0][0] liefert den am häufigsten vorkommenden Wert.
    # Dieser dominante Abschnitt dient als Namensbasis für die Ausgabe-Layer bzw.
    # GeoPackage-Layernamen (z. B. layer_allpoints_<Abschnitt>).
    layoutparams_dict['value_dominantsection'] = (
        Counter(f[field_section] for f in vertex_feats).most_common(1)[0][0]
        if vertex_feats else None
    )
    
    ##############################################################################################################

    # Höchsten "distance"-Wert über alle Features in layer_allpoints bestimmen (None-Werte ignoriert).
    # Entspricht der Gesamtlänge/End-Station des Profils und dient als Bezugsgröße für die Offset-Berechnung.
    layoutparams_dict['value_maxdistance'] = max(
        (feat['distance'] for feat in layer_allpoints.getFeatures() if feat['distance'] is not None),
        default=None
    )
    
    ##############################################################################################################

    # "Zone of action": vertikale Ausdehnung des Profils als Differenz zwischen dem
    # höchsten Gelände-Höhenwert (dem_height) und dem niedrigsten Unterkanten-Höhenwert
    # (loweredge_height) über alle Punkte in layer_allpoints (None-Werte ignoriert).
    layoutparams_dict['value_zoneofaction'] = round(
        max(feat['dem_height'] for feat in layer_allpoints.getFeatures() if feat['dem_height'] is not None)
        - min(feat['loweredge_height'] for feat in layer_allpoints.getFeatures() if feat['loweredge_height'] is not None),
        2
    )
    
    ##############################################################################################################
    
    # Höhenkomponente des Schnittstarts: (zoneofaction / scaleheight) * 3.
    # Ist dieser Wert nicht mindestens 3x so groß wie value_table_rowheightsmall,
    # wird stattdessen 3 * value_table_rowheightsmall als Untergrenze verwendet.
    # value_origin_y wird in jedem Fall zum Schluss addiert.
    _startofsection_component = max(
        (layoutparams_dict['value_zoneofaction'] / value_scaleheight) * 3,
        3 * value_table_rowheightsmall
    )
    layoutparams_dict['value_startofsection_y'] = _startofsection_component + value_origin_y

    ##############################################################################################################

    # Mindestabstand der Offsets in Layout-Einheiten: der (dimensionslose) Label-Mindestabstand
    # wird mit dem Längenmaßstab multipliziert, um ihn in die Längeneinheit des Profils zu bringen.
    layoutparams_dict['value_offset_minspace'] = value_table_labelminspace * value_scalelength

    ##############################################################################################################

    # "Erste" Höhenwerte am ersten echten Stützpunkt (topic beginnt mit 'vertex').
    # Aktuell deaktiviert ("toter" Code) - bei Bedarf einkommentieren.
    layoutparams_dict['value_firstdemheight'] = next(
         (feat['dem_height'] for feat in layer_allpoints.getFeatures() if str(feat['topic']).startswith('vertex')),
         None
    )
    
    # layoutparams_dict['value_firstupperedgeheight'] = next(
    #     (feat['upperedge_height'] for feat in layer_allpoints.getFeatures() if str(feat['topic']).startswith('vertex')),
    #     None
    # )
    # layoutparams_dict['value_firstloweredgeheight'] = next(
    #     (feat['loweredge_height'] for feat in layer_allpoints.getFeatures() if str(feat['topic']).startswith('vertex')),
    #     None
    # )

    ##############################################################################################################

    return layoutparams_dict
