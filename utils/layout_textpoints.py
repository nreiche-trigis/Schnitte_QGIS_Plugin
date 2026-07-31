from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsField
from qgis.PyQt.QtCore import QVariant


def layout_textpoints(layer_allpoints, layoutparams_dict):

    crs = layer_allpoints.crs().authid()
    result_layer = QgsVectorLayer(f'Point?crs={crs}', 'textpoints_layout', 'memory')
    result_layer.dataProvider().addAttributes(layer_allpoints.fields())
    result_layer.dataProvider().addAttributes([
        QgsField('label_role', QVariant.String),
        QgsField('label',      QVariant.String),
    ])
    result_layer.updateFields()
 
    ######################################################################################################
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict['value_table_origin_x'] - layoutparams_dict['value_table_labelbox_width'], 
                                                                  layoutparams_dict['value_table_origin_y'] - (0.5 * layoutparams_dict['value_table_rowsmall_height']))))
    basepoint_feat['label'] = 'Geländehöhe'
    basepoint_feat['label_role'] = 'labelbox_demheight'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    ######################################################################################################
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict['value_table_origin_x'] - layoutparams_dict['value_table_labelbox_width'], 
                                                                  layoutparams_dict['value_table_origin_y'] - (1.5 * layoutparams_dict['value_table_rowsmall_height']))))
    basepoint_feat['label'] = 'Fremdleitung Rohroberkante'
    basepoint_feat['label_role'] = 'labelbox_crossings'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    ######################################################################################################
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict['value_table_origin_x'] - layoutparams_dict['value_table_labelbox_width'], 
                                                                  layoutparams_dict['value_table_origin_y'] - (2.5 * layoutparams_dict['value_table_rowsmall_height']))))
    basepoint_feat['label'] = 'KSR Rohroberkante'
    basepoint_feat['label_role'] = 'labelbox_section'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    ######################################################################################################
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict['value_table_origin_x'] - layoutparams_dict['value_table_labelbox_width'], 
                                                                  layoutparams_dict['value_table_origin_y'] - (3 * layoutparams_dict['value_table_rowsmall_height']) - (0.5 * layoutparams_dict['value_table_rowlarge_height']))))
    
    if layoutparams_dict['check_latitudinal']:
        basepoint_feat['label'] = 'Achsabstand'
    else:
        basepoint_feat['label'] = 'Stationierung'
    basepoint_feat['label_role'] = 'labelbox_stationing'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    ######################################################################################################
    ######################################################################################################
    ######################################################################################################
    
    for feat in layer_allpoints.getFeatures():

        value_distance              = feat['distance']
        value_demheight             = feat['dem_height']
        value_upperedgeheight       = feat['upperedge_height']
        value_topic                 = feat['topic']
        value_offsetting_table      = feat['offsetting_table']
        value_offsetting_labelband  = feat['offsetting_labelband']
        value_topo             = feat[layoutparams_dict['field_topo']]
        value_crossing         = feat[layoutparams_dict['field_crossing']]
        value_realz            = feat['realz_height']
        
        if layoutparams_dict['check_latitudinal']:
            value_distancetocentral        = feat['distance_tocentral']
            
        if value_offsetting_table is not None and (value_topic in ('central', 'coarse', 'crossing', 'topo') or str(value_topic).startswith('vertex')):
            
            x = layoutparams_dict['value_table_origin_x'] + (value_offsetting_table / layoutparams_dict['value_scalelength']) - (0.5 * layoutparams_dict['value_table_cell_minwidth'])
            y = layoutparams_dict['value_table_origin_y'] - (0.5 * layoutparams_dict['value_table_rowsmall_height'])
            
            point_feat = QgsFeature(result_layer.fields())
            point_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
            point_feat.setAttributes(feat.attributes() + ['cell_demheight', f'{value_demheight:.2f}'])
            result_layer.dataProvider().addFeature(point_feat)
            
            ######################################################################################################
            
            x = layoutparams_dict['value_table_origin_x'] + (value_offsetting_table / layoutparams_dict['value_scalelength']) - (0.5 * layoutparams_dict['value_table_cell_minwidth'])
            y = layoutparams_dict['value_table_origin_y'] - (3 * layoutparams_dict['value_table_rowsmall_height']) - (0.5 * layoutparams_dict['value_table_rowlarge_height'])
            
            point_feat = QgsFeature(result_layer.fields())
            point_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
            
            if layoutparams_dict['check_latitudinal']:
                point_feat.setAttributes(feat.attributes() + ['cell_stationing', f'{value_distancetocentral:.2f}'])
            else:
                point_feat.setAttributes(feat.attributes() + ['cell_stationing', f'{value_distance:.2f}'])
                
            result_layer.dataProvider().addFeature(point_feat)

            if value_topic == 'crossing':
                
                x = layoutparams_dict['value_table_origin_x'] + (value_offsetting_table / layoutparams_dict['value_scalelength']) - (0.5 * layoutparams_dict['value_table_cell_minwidth'])
                y = layoutparams_dict['value_table_origin_y'] - (1.5 * layoutparams_dict['value_table_rowsmall_height'])
                
                point_feat = QgsFeature(result_layer.fields())
                point_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
                point_feat.setAttributes(feat.attributes() + ['cell_crossings', f'{value_realz:.2f}'])
                result_layer.dataProvider().addFeature(point_feat)
                
            if str(value_topic).startswith('vertex') and value_offsetting_table is not None:
                
                x = layoutparams_dict['value_table_origin_x'] + (value_offsetting_table / layoutparams_dict['value_scalelength']) - (0.5 * layoutparams_dict['value_table_cell_minwidth'])
                y = layoutparams_dict['value_table_origin_y'] - (2.5 * layoutparams_dict['value_table_rowsmall_height'])
                
                point_feat = QgsFeature(result_layer.fields())
                point_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
                point_feat.setAttributes(feat.attributes() + ['cell_section', f'{value_upperedgeheight:.2f}'])
                result_layer.dataProvider().addFeature(point_feat)
                
    ######################################################################################################
    ######################################################################################################
    ######################################################################################################
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict['value_table_origin_x'] - (5/6 * layoutparams_dict['value_table_labelbox_width']), 
                                                                  layoutparams_dict['value_table_origin_y'])))
    basepoint_feat['label'] = None
    basepoint_feat['label_role'] = 'metainfolabel_triangle_bottomheight'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    ######################################################################################################
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict['value_table_origin_x'] - layoutparams_dict['value_table_labelbox_width'], 
                                                                      layoutparams_dict['value_table_origin_y'] + (1.5 * layoutparams_dict['value_table_metainfolabel_height']))))
    basepoint_feat['label'] = f'NHN {layoutparams_dict["value_bottomheight"]:.2f}'
    basepoint_feat['label_role'] = 'metainfolabel_bottomheight'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    ######################################################################################################

    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict['value_table_origin_x'] - layoutparams_dict['value_table_labelbox_width'], 
                                                                    layoutparams_dict['value_table_origin_y'] + (2.5 * layoutparams_dict['value_table_metainfolabel_height']))))
    basepoint_feat['label'] = f'Achse {layoutparams_dict["value_dominantsection"]}'
    basepoint_feat['label_role'] = 'metainfolabel_dominantsection'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    ######################################################################################################
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict['value_table_origin_x'] - layoutparams_dict['value_table_labelbox_width'], 
                                                                        layoutparams_dict['value_table_origin_y'] + (3.5 * layoutparams_dict['value_table_metainfolabel_height']))))
    basepoint_feat['label'] = f'{layoutparams_dict["value_bb_start"]} - {layoutparams_dict["value_bb_end"]}'
    basepoint_feat['label_role'] = 'metainfolabel_bbstartend'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    ######################################################################################################
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict['value_table_origin_x'] - layoutparams_dict['value_table_labelbox_width'], 
                                                                        layoutparams_dict['value_table_origin_y'] + (4.5 * layoutparams_dict['value_table_metainfolabel_height']))))

    # Prefix by section type: LS = Laengsschnitt, QS = Querschnitt.
    if layoutparams_dict['check_longitudinal']:
        value_label = 'LS '
    elif layoutparams_dict['check_latitudinal']:
        value_label = 'QS '
    else:
        value_label = ''

    # Iteration number, zero-padded to one digit more than the maximum itself needs:
    # max 1-9 -> "01".."09", max 10-99 -> "001".."099", max 100-999 -> "0001".."0999".
    value_iterator_width = len(str(layoutparams_dict['value_sectioniterator_max'])) + 1
    value_label += f'{layoutparams_dict["value_sectioniterator"]:0{value_iterator_width}d}'

    basepoint_feat['label'] = value_label
    basepoint_feat['label_role'] = 'metainfolabel_sectioniterator'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    ######################################################################################################
    ######################################################################################################
    ######################################################################################################

    return result_layer


