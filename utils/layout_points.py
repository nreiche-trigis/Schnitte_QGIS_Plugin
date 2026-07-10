from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsField
from qgis.PyQt.QtCore import QVariant

def layout_points(layer_allpoints,
                    field_bb,
                    field_bb_start,
                    field_bb_end,
					value_layoutheight,
					layoutparams_dict):
    
    crs = layer_allpoints.crs().authid()
    result_layer = QgsVectorLayer(f'Point?crs={crs}', 'result', 'memory')
    result_layer.dataProvider().addAttributes(layer_allpoints.fields())
    result_layer.dataProvider().addAttributes([
        QgsField('label_role', QVariant.String),
        QgsField('label',      QVariant.String),
    ])
    result_layer.updateFields()
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_center_rowlabel / 1000, layoutparams_dict.layoutparam_y_firstrow_above / 1000)))
    basepoint_feat['label'] = 'Geländehöhe (NHN)'
    basepoint_feat['label_role'] = 'label_rows'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_center_rowlabel / 1000, layoutparams_dict.layoutparam_y_secondrow_above / 1000)))
    basepoint_feat['label'] = 'Fremdleitung (NHN)'
    basepoint_feat['label_role'] = 'label_rows'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_center_rowlabel / 1000, layoutparams_dict.layoutparam_y_thirdrow_above / 1000)))
    basepoint_feat['label'] = 'KSR-Rohroberkante (NHN)'
    basepoint_feat['label_role'] = 'label_rows'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_center_rowlabel / 1000, layoutparams_dict.layoutparam_y_fourthrow_above / 1000)))
    basepoint_feat['label'] = 'Stationierung'
    basepoint_feat['label_role'] = 'label_rows'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, (value_layoutheight * 0.435) / 1000)))
    basepoint_feat['label'] = 'Ende: ' + field_bb_end
    basepoint_feat['label_role'] = 'label_ende'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, (value_layoutheight * 0.45) / 1000)))
    basepoint_feat['label'] = 'Beginn: ' + field_bb_start
    basepoint_feat['label_role'] = 'label_beginn'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, (value_layoutheight * 0.50) / 1000)))
    basepoint_feat['label'] = field_bb
    basepoint_feat['label_role'] = 'label_section'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    basepoint_feat = QgsFeature(result_layer.fields())
    basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, (value_layoutheight * 0.52) / 1000)))
    basepoint_feat['label'] = 'Sektion/Abschnitt:'
    basepoint_feat['label_role'] = 'label_sektionabschnitt'
    result_layer.dataProvider().addFeature(basepoint_feat)
    
    return result_layer