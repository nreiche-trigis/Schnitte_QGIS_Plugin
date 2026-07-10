from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsField
from qgis.PyQt.QtCore import QVariant


def layout_fixed(layer_allpoints,
                      layoutparams_dict,
                      value_maxdistance,
                      value_scaleheight,
                      value_scalelength):
    
    crs = layer_allpoints.crs().authid()
    result_layer = QgsVectorLayer(f'LineString?crs={crs}', 'section_layout', 'memory')
    result_layer.dataProvider().addAttributes(layer_allpoints.fields())
    result_layer.dataProvider().addAttributes([
        QgsField('label_role', QVariant.String),
        QgsField('label',      QVariant.String),
    ])
    result_layer.updateFields()
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_origin / 1000),
					QgsPointXY((layoutparams_dict.layoutparam_x_origin / 1000) + (value_maxdistance / value_scalelength), layoutparams_dict.layoutparam_y_origin / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
     ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_firstrow / 1000),
					QgsPointXY((layoutparams_dict.layoutparam_x_origin / 1000) + (value_maxdistance / value_scalelength), layoutparams_dict.layoutparam_y_firstrow / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_secondrow / 1000),
					QgsPointXY((layoutparams_dict.layoutparam_x_origin / 1000) + (value_maxdistance / value_scalelength), layoutparams_dict.layoutparam_y_secondrow / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_thirdrow / 1000),
					QgsPointXY((layoutparams_dict.layoutparam_x_origin / 1000) + (value_maxdistance / value_scalelength), layoutparams_dict.layoutparam_y_thirdrow / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_fourthrow / 1000),
					QgsPointXY((layoutparams_dict.layoutparam_x_origin / 1000) + (value_maxdistance / value_scalelength), layoutparams_dict.layoutparam_y_fourthrow / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    ######################################################################################################
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, layoutparams_dict.layoutparam_y_origin / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_rightborder_rowlabel / 1000, layoutparams_dict.layoutparam_y_origin / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, layoutparams_dict.layoutparam_y_firstrow / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_rightborder_rowlabel / 1000, layoutparams_dict.layoutparam_y_firstrow / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, layoutparams_dict.layoutparam_y_secondrow / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_rightborder_rowlabel / 1000, layoutparams_dict.layoutparam_y_secondrow / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, layoutparams_dict.layoutparam_y_thirdrow / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_rightborder_rowlabel / 1000, layoutparams_dict.layoutparam_y_thirdrow / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, layoutparams_dict.layoutparam_y_fourthrow / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_rightborder_rowlabel / 1000, layoutparams_dict.layoutparam_y_fourthrow / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    ######################################################################################################
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_rightborder_rowlabel / 1000, layoutparams_dict.layoutparam_y_origin / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_origin / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_rightborder_rowlabel / 1000, layoutparams_dict.layoutparam_y_firstrow / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_firstrow / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_rightborder_rowlabel / 1000, layoutparams_dict.layoutparam_y_secondrow / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_secondrow/ 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_rightborder_rowlabel / 1000, layoutparams_dict.layoutparam_y_thirdrow / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_thirdrow/ 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_rightborder_rowlabel / 1000, layoutparams_dict.layoutparam_y_fourthrow / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_fourthrow/ 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    ######################################################################################################
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_upperlimit_above / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_fourthrow/ 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY((layoutparams_dict.layoutparam_x_origin / 1000) + (value_maxdistance / value_scalelength), layoutparams_dict.layoutparam_y_upperlimit_above / 1000),
					QgsPointXY((layoutparams_dict.layoutparam_x_origin / 1000) + (value_maxdistance / value_scalelength), layoutparams_dict.layoutparam_y_fourthrow/ 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY((layoutparams_dict.layoutparam_x_origin / 1000) + (value_maxdistance / value_scalelength), layoutparams_dict.layoutparam_y_upperlimit_above / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_upperlimit_above / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY((layoutparams_dict.layoutparam_x_origin / 1000) + (value_maxdistance / value_scalelength), layoutparams_dict.layoutparam_y_upperlimit / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_origin / 1000, layoutparams_dict.layoutparam_y_upperlimit / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    ######################################################################################################
    
    baseline_feat = QgsFeature(result_layer.fields())
    baseline_feat.setGeometry(QgsGeometry.fromPolylineXY([
					QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, layoutparams_dict.layoutparam_y_origin / 1000),
					QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, layoutparams_dict.layoutparam_y_fourthrow / 1000),
				]))
    baseline_feat['label_role'] = 'fixed'
    result_layer.dataProvider().addFeature(baseline_feat)
    
    return result_layer