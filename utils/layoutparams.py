import math
from collections import Counter

def layoutparams(layer_pointcollection,
					value_scaleheight,
				    value_scalelength,
					value_table_origin_x,
					value_table_origin_y,
					field_section,
					field_crossing,
					field_diameter,
					field_topo,
					field_central,
					value_table_cell_minwidth,
					value_table_rowsmall_height,
					value_table_rowlarge_height,
					value_table_labelbox_width,
					value_table_metainfolabel_height,
					check_elongation,
					check_longitudinal,
					check_latitudinal,
					value_offsetalgo,
                    value_bb,
                    value_bb_start,
                    value_bb_end,
                    value_sectioniterator,
                    value_sectioniterator_max):
    
    """
    Erzeugt das Layout-Parameter-Dictionary.
    """

    layoutparams_dict = {}

    ##############################################################################################################

    # Sämtliche Eingabewerte der Funktion unverändert ins Dict übernehmen,
    # damit sie zusammen mit den abgeleiteten Werten zur Verfügung stehen.
    layoutparams_dict['layer_pointcollection']            = layer_pointcollection
    layoutparams_dict['value_scaleheight']                = value_scaleheight
    layoutparams_dict['value_scalelength']                = value_scalelength
    layoutparams_dict['value_table_origin_x']             = value_table_origin_x
    layoutparams_dict['value_table_origin_y']             = value_table_origin_y
    
    layoutparams_dict['field_section']                    = field_section
    layoutparams_dict['field_crossing']                   = field_crossing
    layoutparams_dict['field_diameter']                   = field_diameter
    layoutparams_dict['field_topo']                       = field_topo
    layoutparams_dict['field_central']                    = field_central
    
    layoutparams_dict['value_table_cell_minwidth']        = value_table_cell_minwidth
    layoutparams_dict['value_table_rowsmall_height']      = value_table_rowsmall_height
    layoutparams_dict['value_table_rowlarge_height']      = value_table_rowlarge_height
    layoutparams_dict['value_table_labelbox_width']       = value_table_labelbox_width
    layoutparams_dict['value_table_metainfolabel_height'] = value_table_metainfolabel_height

    layoutparams_dict['check_elongation']                 = check_elongation
    layoutparams_dict['check_longitudinal']               = check_longitudinal
    layoutparams_dict['check_latitudinal']                = check_latitudinal

    layoutparams_dict['value_offsetalgo']                 = value_offsetalgo

    layoutparams_dict['value_bb']                         = value_bb
    layoutparams_dict['value_bb_start']                   = value_bb_start
    layoutparams_dict['value_bb_end']                     = value_bb_end

    layoutparams_dict['value_sectioniterator']            = value_sectioniterator
    layoutparams_dict['value_sectioniterator_max']        = value_sectioniterator_max

    ##############################################################################################################

    # Determine the "distance" values of the first and last "real" original vertex.
    # topic == 'vertex' filters out the extended vertices (topic == 'vertex_elongated'),
    # so that only the vertices of the original section line remain.
    # The points are already sorted ascending by "distance" (see heightattribution),
    # hence the first and last feature give the start and end station of the real profile.
    vertex_feats = [f for f in layer_pointcollection.getFeatures() if f['topic'] == 'vertex']
    layoutparams_dict['value_distance_firstrealvertex']   = vertex_feats[0]['distance']  if vertex_feats else None
    layoutparams_dict['value_distance_lastrealvertex']    = vertex_feats[-1]['distance'] if vertex_feats else None
    
    ##############################################################################################################

    # Determine the most frequent section value (field_section) among the real vertices.
    # The occurrences of field_section are counted across all "vertex" points;
    # most_common(1)[0][0] returns the most frequently occurring value.
    # This dominant section serves as the naming base for the output layers resp.
    # GeoPackage layer names (e.g. layer_pointcollection_<section>).
    layoutparams_dict['value_dominantsection']            = (
        Counter(f[field_section] for f in vertex_feats).most_common(1)[0][0]
        if vertex_feats else None
    )
    
    ##############################################################################################################

    # Determine the highest "distance" value across all features in layer_pointcollection (NULL values ignored).
    # Corresponds to the total length / end station of the profile and serves as the reference for the offset calculation.
    layoutparams_dict['value_maxdistance']                = max(
        (feat['distance'] for feat in layer_pointcollection.getFeatures() if feat['distance'] is not None),
        default=None
    )
    
    ##############################################################################################################

    # "Zone of action": vertical extent of the profile as the difference between the
    # highest terrain elevation value (dem_height) and the lowest lower-edge elevation value
    # (loweredge_height) across all points in layer_pointcollection (NULL values ignored).
    layoutparams_dict['value_zoneofaction']               = round(
        max(feat['dem_height'] for feat in layer_pointcollection.getFeatures() if feat['dem_height'] is not None)
        - min(feat['loweredge_height'] for feat in layer_pointcollection.getFeatures() if feat['loweredge_height'] is not None),
        2
    )
    
    ##############################################################################################################
    
    # "First" elevation value at the first real vertex (topic starts with 'vertex').
    layoutparams_dict['value_firstdemheight']             = next(
         (feat['dem_height'] for feat in layer_pointcollection.getFeatures() if str(feat['topic']).startswith('vertex')),
         None
    )

    # Same "first" values taken at that same first real vertex, but for the upper and lower
    # pipe edges (upperedge_height / loweredge_height). Together with value_firstdemheight they
    # describe the full elevation reference (terrain, top and bottom of the pipe) at the
    # section start. None if no vertex point exists.
    layoutparams_dict['value_firstupperedgeheight']       = next(
         (feat['upperedge_height'] for feat in layer_pointcollection.getFeatures() if str(feat['topic']).startswith('vertex')),
         None
    )
    layoutparams_dict['value_firstloweredgeheight']       = next(
         (feat['loweredge_height'] for feat in layer_pointcollection.getFeatures() if str(feat['topic']).startswith('vertex')),
         None
    )

    ##############################################################################################################

    # Height component of the section start: (value_zoneofaction / value_scaleheight) * 3.
    # If that value is not at least 3x value_table_rowsmall_height, the latter lower bound
    # (3 * value_table_rowsmall_height) is used instead. value_table_origin_y is always
    # added at the very end.
    startofsection_component = max(
        (layoutparams_dict['value_zoneofaction'] / value_scaleheight) * 3,
        3 * value_table_rowsmall_height,
    )

    # Optional refinement: make the reference elevation at the section start land on a whole
    # meter value (e.g. 15.00). The reference elevation is:
    #     value_firstdemheight - (startofsection_component * value_scaleheight)
    # It is rounded DOWN to the next whole meter, and startofsection_component is recomputed
    # so the equation yields exactly that whole meter. Rounding down can only enlarge the
    # component, so max() keeps whichever is larger - the lower bound above is never undercut
    # and the section is never clipped.
    first_dem_height = layoutparams_dict['value_firstdemheight']
    bottom_elevation = None
    if first_dem_height is not None:
        bottom_elevation = math.floor(first_dem_height - startofsection_component * value_scaleheight)
        component_to_whole_meter = (first_dem_height - bottom_elevation) / value_scaleheight
        startofsection_component = max(startofsection_component, component_to_whole_meter)

    layoutparams_dict['value_startofsection_y']           = startofsection_component + value_table_origin_y
    layoutparams_dict['value_bottomheight']               = bottom_elevation

    ##############################################################################################################

    # Y start value of the offsets: one third of value_startofsection_y.
    layoutparams_dict['value_offsetstart_y']              = layoutparams_dict['value_startofsection_y'] / 2.5

    ##############################################################################################################

    # Y end value of the offsets: one quarter of value_startofsection_y.
    layoutparams_dict['value_offsetend_y']                = layoutparams_dict['value_startofsection_y'] / 4

    ##############################################################################################################

    # Minimum spacing of the offsets in layout units: the (dimensionless) minimum label spacing
    # is multiplied by the length scale to convert it into the length unit of the profile.
    layoutparams_dict['value_offset_minspace']            = value_table_cell_minwidth * value_scalelength

    ##############################################################################################################

    return layoutparams_dict
