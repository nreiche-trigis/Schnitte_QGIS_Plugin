from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsField
from qgis.PyQt.QtCore import QVariant

def layout_crossing(layer_allpoints,
                            value_firstdemheight, 
                            value_firstupperedgeheight,
                            value_distance_firstrealvertex,
                            value_distance_lastrealvertex,
                            value_scaleheight,
                            value_scalelength,
                            layoutparams_dict,
                            field_crossing,
                            check_latitudinal):

    crs = layer_allpoints.crs().authid()
    result_layer = QgsVectorLayer(f'LineString?crs={crs}', 'crossing_layout', 'memory')
    result_layer.dataProvider().addAttributes(layer_allpoints.fields())
    result_layer.dataProvider().addAttributes([
        QgsField('label_role', QVariant.String),
        QgsField('label',      QVariant.String),
    ])
    result_layer.updateFields()
    
    for feat in layer_allpoints.getFeatures():

        value_distance        = feat['distance']
        value_demheight       = feat['dem_height']
        value_upperedgeheight = feat['upperedge_height']
        value_loweredgeheight = feat['loweredge_height']
        value_topic           = feat['topic']
        value_offset          = feat['offset']
        value_crossing        = feat[field_crossing]
        value_realz           = feat.geometry().constGet().z()
        
        if check_latitudinal:
            value_distancetocentral        = feat['distance_tocentral']
        
        ####################################################################
        
        if value_topic == 'crossing' and value_offset is not None:
            
            x_start = (layoutparams_dict.layoutparam_x_origin / 1000) + (value_distance / value_scalelength)
            y_start = (layoutparams_dict.layoutparam_y_offset_start / 1000)
            x_end =   (layoutparams_dict.layoutparam_x_origin / 1000) + (value_offset / value_scalelength)
            y_end =   (layoutparams_dict.layoutparam_y_offset_end / 1000)
            
            line_feat = QgsFeature(result_layer.fields())
            line_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x_start, y_start), QgsPointXY(x_end, y_end)]))
            line_feat.setAttributes(feat.attributes() + [None, None])
            result_layer.dataProvider().addFeature(line_feat)
            
            ####################################################################
            
            x_start = (layoutparams_dict.layoutparam_x_origin / 1000) + (value_offset / value_scalelength)
            y_start = (layoutparams_dict.layoutparam_y_offset_end / 1000)
            y_end =   (layoutparams_dict.layoutparam_y_origin / 1000)
            
            line_feat = QgsFeature(result_layer.fields())
            line_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x_start, y_start), QgsPointXY(x_start, y_end)]))
            label = (str(value_crossing) + ' (' + f'{round(value_upperedgeheight - value_realz, 2):.2f}' + ')') if field_crossing is not None else f'{round(value_upperedgeheight - value_realz, 2):.2f}'
            line_feat.setAttributes(feat.attributes() + ['band_fremdleitungen_art'] + [label])
            result_layer.dataProvider().addFeature(line_feat)
            
            ####################################################################
            
            x_start = (layoutparams_dict.layoutparam_x_origin / 1000) + (value_offset / value_scalelength)
            y_start = (layoutparams_dict.layoutparam_y_origin / 1000)
            y_end =   (layoutparams_dict.layoutparam_y_firstrow / 1000)

            line_feat = QgsFeature(result_layer.fields())
            line_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x_start, y_start), QgsPointXY(x_start, y_end)]))
            line_feat.setAttributes(feat.attributes() + ['band_gelaendehoehe', f'{value_demheight:.2f}'])
            result_layer.dataProvider().addFeature(line_feat)
            
            ####################################################################
            
            x_start = (layoutparams_dict.layoutparam_x_origin / 1000) + (value_offset / value_scalelength)
            y_start = (layoutparams_dict.layoutparam_y_firstrow / 1000)
            y_end =   (layoutparams_dict.layoutparam_y_secondrow / 1000)
            
            line_feat = QgsFeature(result_layer.fields())
            line_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x_start, y_start), QgsPointXY(x_start, y_end)]))
            label = f'{value_realz:.2f}'
            line_feat.setAttributes(feat.attributes() + ['band_fremdleitungen'] + [label])
            result_layer.dataProvider().addFeature(line_feat)

            ####################################################################
            
            x_start = (layoutparams_dict.layoutparam_x_origin / 1000) + (value_offset / value_scalelength)
            y_start = (layoutparams_dict.layoutparam_y_thirdrow / 1000)
            y_end =   (layoutparams_dict.layoutparam_y_fourthrow / 1000)
            
            line_feat = QgsFeature(result_layer.fields())
            line_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x_start, y_start), QgsPointXY(x_start, y_end)]))
            
            if check_latitudinal:
                line_feat.setAttributes(feat.attributes() + ['band_achsabstand', f'{value_distancetocentral:.2f}'])
            else:
                line_feat.setAttributes(feat.attributes() + ['band_stationierung', f'{value_distance:.2f}'])
                
            result_layer.dataProvider().addFeature(line_feat)

            if ((value_distance < value_distance_firstrealvertex or
                  value_distance > value_distance_lastrealvertex) or
                 (value_distance_firstrealvertex <= value_distance <= value_distance_lastrealvertex and
                  value_realz < value_upperedgeheight)):

                x_start = (layoutparams_dict.layoutparam_x_origin / 1000) + (value_distance / value_scalelength)
                y_start = ((value_realz - value_firstdemheight) / value_scaleheight)  + (layoutparams_dict.layoutparam_y_75p / 1000)
                y_end =   (layoutparams_dict.layoutparam_y_offset_start / 1000)

                line_feat = QgsFeature(result_layer.fields())
                line_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x_start, y_start), QgsPointXY(x_start, y_end)]))
                line_feat.setAttributes(feat.attributes() + [None, None])
                result_layer.dataProvider().addFeature(line_feat)

            if (value_distance_firstrealvertex <= value_distance <= value_distance_lastrealvertex and
                  value_realz > value_upperedgeheight):
                
                x_start = (layoutparams_dict.layoutparam_x_origin / 1000) + (value_distance / value_scalelength)
                y_start = ((value_realz - value_firstdemheight) / value_scaleheight) + (layoutparams_dict.layoutparam_y_75p / 1000)
                y_end   = ((value_upperedgeheight - value_firstupperedgeheight) / value_scaleheight) + (layoutparams_dict.layoutparam_y_75p / 1000) - ((value_firstdemheight - value_firstupperedgeheight) / value_scaleheight)
                
                line_feat = QgsFeature(result_layer.fields())
                line_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x_start, y_start), QgsPointXY(x_start, y_end)]))
                line_feat.setAttributes(feat.attributes() + [None, None])
                result_layer.dataProvider().addFeature(line_feat)
                
                ####################################################################
                
                x_start = (layoutparams_dict.layoutparam_x_origin / 1000) + (value_distance / value_scalelength)
                y_start = ((value_upperedgeheight - value_firstupperedgeheight) / value_scaleheight) + (layoutparams_dict.layoutparam_y_75p / 1000) - ((value_firstdemheight - value_firstupperedgeheight) / value_scaleheight) - ((value_upperedgeheight - value_loweredgeheight) / value_scaleheight)
                y_end =   (layoutparams_dict.layoutparam_y_offset_start / 1000)
                
                line_feat = QgsFeature(result_layer.fields())
                line_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x_start, y_start), QgsPointXY(x_start, y_end)]))
                line_feat.setAttributes(feat.attributes() + [None, None])
                result_layer.dataProvider().addFeature(line_feat)

    return result_layer