# -*- coding: utf-8 -*-
import processing
from qgis.core import (
	QgsProject, QgsVectorLayer, QgsFeature, QgsGeometry, QgsField,
	QgsPointXY, QgsLineString,
)
from qgis.PyQt.QtCore import QVariant

def calc_3dlinelength(linie, startpunkt, endpunkt, respectorder=True):
	"""
	linie:        QgsVectorLayer (LineStringZ, file oder memory)
	startpunkt:   QgsVectorLayer (memory) / QgsFeature / QgsGeometry (PointZ)
	endpunkt:     QgsVectorLayer (memory) / QgsFeature / QgsGeometry (PointZ)
	respectorder: bool – wenn True, wird die Reihenfolge start→end berücksichtigt
	"""
	crs = linie.crs().authid()
	offset = 1.0

	linie = processing.run('native:dissolve', {
		'INPUT': linie,
		'FIELD': [],
		'OUTPUT': 'memory:',
	})['OUTPUT']
	linie.dataProvider().deleteAttributes(list(range(linie.fields().count())))
	linie.updateFields()

	def _to_geometry(obj):
		if isinstance(obj, QgsVectorLayer):
			return next(obj.getFeatures()).geometry()
		if isinstance(obj, QgsFeature):
			return obj.geometry()
		return obj

	start_geom = _to_geometry(startpunkt)
	end_geom = _to_geometry(endpunkt)
	startpunkt = QgsFeature()
	startpunkt.setGeometry(start_geom)
	endpunkt = QgsFeature()
	endpunkt.setGeometry(end_geom)
	start_pt = start_geom.asPoint()
	end_pt = end_geom.asPoint()

	start_pt_layer = QgsVectorLayer(f'Point?crs={crs}', 'start_pt', 'memory')
	start_pt_layer.dataProvider().addAttributes([QgsField('role', QVariant.String)])
	start_pt_layer.updateFields()
	start_pt_feat = QgsFeature(start_pt_layer.fields())
	start_pt_feat.setGeometry(QgsGeometry.fromPointXY(start_pt))
	start_pt_feat['role'] = 'startvertex'
	start_pt_layer.dataProvider().addFeature(start_pt_feat)
	start_pt_layer.updateExtents()

	end_pt_layer = QgsVectorLayer(f'Point?crs={crs}', 'end_pt', 'memory')
	end_pt_layer.dataProvider().addAttributes([QgsField('role', QVariant.String)])
	end_pt_layer.updateFields()
	end_pt_feat = QgsFeature(end_pt_layer.fields())
	end_pt_feat.setGeometry(QgsGeometry.fromPointXY(end_pt))
	end_pt_feat['role'] = 'endvertex'
	end_pt_layer.dataProvider().addFeature(end_pt_feat)
	end_pt_layer.updateExtents()

	# Startpunkt – horizontale Linie
	start_line_horizontal = QgsVectorLayer(f'LineString?crs={crs}', 'start_line_horizontal', 'memory')
	feat = QgsFeature()
	feat.setGeometry(QgsGeometry.fromPolylineXY([
		QgsPointXY(start_pt.x() - offset, start_pt.y()),
		QgsPointXY(start_pt.x() + offset, start_pt.y()),
	]))
	start_line_horizontal.dataProvider().addFeature(feat)
	start_line_horizontal.updateExtents()

	# Startpunkt – vertikale Linie
	start_line_vertical = QgsVectorLayer(f'LineString?crs={crs}', 'start_line_vertical', 'memory')
	feat = QgsFeature()
	feat.setGeometry(QgsGeometry.fromPolylineXY([
		QgsPointXY(start_pt.x(), start_pt.y() - offset),
		QgsPointXY(start_pt.x(), start_pt.y() + offset),
	]))
	start_line_vertical.dataProvider().addFeature(feat)
	start_line_vertical.updateExtents()

	# Endpunkt – horizontale Linie
	end_line_horizontal = QgsVectorLayer(f'LineString?crs={crs}', 'end_line_horizontal', 'memory')
	feat = QgsFeature()
	feat.setGeometry(QgsGeometry.fromPolylineXY([
		QgsPointXY(end_pt.x() - offset, end_pt.y()),
		QgsPointXY(end_pt.x() + offset, end_pt.y()),
	]))
	end_line_horizontal.dataProvider().addFeature(feat)
	end_line_horizontal.updateExtents()

	# Endpunkt – vertikale Linie
	end_line_vertical = QgsVectorLayer(f'LineString?crs={crs}', 'end_line_vertical', 'memory')
	feat = QgsFeature()
	feat.setGeometry(QgsGeometry.fromPolylineXY([
		QgsPointXY(end_pt.x(), end_pt.y() - offset),
		QgsPointXY(end_pt.x(), end_pt.y() + offset),
	]))
	end_line_vertical.dataProvider().addFeature(feat)
	end_line_vertical.updateExtents()

	start_verti_end_verti = processing.run('native:mergevectorlayers', {
		'LAYERS': [start_line_vertical, end_line_vertical],
		'OUTPUT': 'memory:',
	})['OUTPUT']

	start_verti_end_hori = processing.run('native:mergevectorlayers', {
		'LAYERS': [start_line_vertical, end_line_horizontal],
		'OUTPUT': 'memory:',
	})['OUTPUT']

	start_hori_end_verti = processing.run('native:mergevectorlayers', {
		'LAYERS': [start_line_horizontal, end_line_vertical],
		'OUTPUT': 'memory:',
	})['OUTPUT']

	start_hori_end_hori = processing.run('native:mergevectorlayers', {
		'LAYERS': [start_line_horizontal, end_line_horizontal],
		'OUTPUT': 'memory:',
	})['OUTPUT']

	linesplit_start_verti_end_verti = processing.run('native:splitwithlines', {
		'INPUT': linie,
		'LINES': start_verti_end_verti,
		'OUTPUT': 'memory:',
	})['OUTPUT']

	linesplit_start_verti_end_hori = processing.run('native:splitwithlines', {
		'INPUT': linie,
		'LINES': start_verti_end_hori,
		'OUTPUT': 'memory:',
	})['OUTPUT']

	linesplit_start_hori_end_verti = processing.run('native:splitwithlines', {
		'INPUT': linie,
		'LINES': start_hori_end_verti,
		'OUTPUT': 'memory:',
	})['OUTPUT']

	linesplit_start_hori_end_hori = processing.run('native:splitwithlines', {
		'INPUT': linie,
		'LINES': start_hori_end_hori,
		'OUTPUT': 'memory:',
	})['OUTPUT']

	best_linesplit = max(
		[linesplit_start_verti_end_verti, linesplit_start_verti_end_hori,
		 linesplit_start_hori_end_verti, linesplit_start_hori_end_hori],
		key=lambda lyr: lyr.featureCount()
	)

	linesplit_vertices = processing.run('native:extractvertices', {
		'INPUT': best_linesplit,
		'OUTPUT': 'memory:',
	})['OUTPUT']

	linesplit_vertices.dataProvider().addAttributes([QgsField('role', QVariant.String)])
	linesplit_vertices.updateFields()

	role_idx = linesplit_vertices.fields().indexOf('role')

	start_geom_ref = QgsGeometry.fromPointXY(start_pt)
	end_geom_ref = QgsGeometry.fromPointXY(end_pt)
	nearest_start_id = min(linesplit_vertices.getFeatures(), key=lambda f: f.geometry().distance(start_geom_ref)).id()
	nearest_end_id = min(linesplit_vertices.getFeatures(), key=lambda f: f.geometry().distance(end_geom_ref)).id()
	linesplit_vertices.dataProvider().changeAttributeValues({nearest_start_id: {role_idx: 'startvertex'}})
	linesplit_vertices.dataProvider().changeAttributeValues({nearest_end_id: {role_idx: 'endvertex'}})

	all_feats = list(linesplit_vertices.getFeatures())
	role_indices = {f['role']: i for i, f in enumerate(all_feats) if f['role'] in ('startvertex', 'endvertex')}
	keep_from = min(role_indices['startvertex'], role_indices['endvertex'])
	keep_to = max(role_indices['startvertex'], role_indices['endvertex'])
	ids_to_delete = [f.id() for i, f in enumerate(all_feats) if not (keep_from <= i <= keep_to)]
	linesplit_vertices.dataProvider().deleteFeatures(ids_to_delete)
	linesplit_vertices.updateExtents()

	seen_wkb = set()
	duplicate_ids = []
	for f in linesplit_vertices.getFeatures():
		wkb = f.geometry().asWkb()
		if wkb in seen_wkb:
			duplicate_ids.append(f.id())
		else:
			seen_wkb.add(wkb)
	if duplicate_ids:
		linesplit_vertices.dataProvider().deleteFeatures(duplicate_ids)
		linesplit_vertices.updateExtents()

	if respectorder:
		ordered_feats = list(linesplit_vertices.getFeatures())
		idx_start = next(i for i, f in enumerate(ordered_feats) if f['role'] == 'startvertex')
		idx_end = next(i for i, f in enumerate(ordered_feats) if f['role'] == 'endvertex')
		order_reversed = idx_end < idx_start
	else:
		order_reversed = False

	pts = [f.geometry().constGet().clone() for f in linesplit_vertices.getFeatures()]
	line_geom = QgsLineString(pts)
	line_length_3d = sum(
		((line_geom.pointN(j + 1).x() - line_geom.pointN(j).x()) ** 2 +
		 (line_geom.pointN(j + 1).y() - line_geom.pointN(j).y()) ** 2 +
		 (line_geom.pointN(j + 1).z() - line_geom.pointN(j).z()) ** 2) ** 0.5
		for j in range(line_geom.numPoints() - 1)
	)

	if order_reversed:
		line_length_3d = -line_length_3d

	linesplit_vertices.setName(f'linesplit_vertices_{round(line_length_3d, 2)}')

	del (linie, start_pt_layer, end_pt_layer,
		 start_line_horizontal, start_line_vertical,
		 end_line_horizontal, end_line_vertical,
		 start_verti_end_verti, start_verti_end_hori,
		 start_hori_end_verti, start_hori_end_hori,
		 linesplit_start_verti_end_verti, linesplit_start_verti_end_hori,
		 linesplit_start_hori_end_verti, linesplit_start_hori_end_hori,
		 best_linesplit, linesplit_vertices)

	return float(line_length_3d)

#######################################################################################################

basepoint_feat = QgsFeature(punkte_layout.fields())
basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_center_rowlabel / 1000, layoutparams_dict.layoutparam_y_firstrow_above / 1000)))
basepoint_feat['label'] = 'Geländehöhe (NHN)'
basepoint_feat['label_role'] = 'label_rows'
punkte_layout.dataProvider().addFeature(basepoint_feat)
    
basepoint_feat = QgsFeature(punkte_layout.fields())
basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_center_rowlabel / 1000, layoutparams_dict.layoutparam_y_secondrow_above / 1000)))
basepoint_feat['label'] = 'Fremdleitung (NHN)'
basepoint_feat['label_role'] = 'label_rows'
punkte_layout.dataProvider().addFeature(basepoint_feat)
    
basepoint_feat = QgsFeature(punkte_layout.fields())
basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_center_rowlabel / 1000, layoutparams_dict.layoutparam_y_thirdrow_above / 1000)))
basepoint_feat['label'] = 'KSR-Rohroberkante (NHN)'
basepoint_feat['label_role'] = 'label_rows'
punkte_layout.dataProvider().addFeature(basepoint_feat)
    
basepoint_feat = QgsFeature(punkte_layout.fields())
basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_center_rowlabel / 1000, layoutparams_dict.layoutparam_y_fourthrow_above / 1000)))
basepoint_feat['label'] = 'Stationierung'
basepoint_feat['label_role'] = 'label_rows'
punkte_layout.dataProvider().addFeature(basepoint_feat)
    
basepoint_feat = QgsFeature(punkte_layout.fields())
basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, (value_layoutheight * 0.435) / 1000)))
basepoint_feat['label'] = 'Ende: ' + grenzbox_field_ende_value
basepoint_feat['label_role'] = 'label_ende'
punkte_layout.dataProvider().addFeature(basepoint_feat)
    
basepoint_feat = QgsFeature(punkte_layout.fields())
basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, (value_layoutheight * 0.45) / 1000)))
basepoint_feat['label'] = 'Beginn: ' + grenzbox_field_beginn_value
basepoint_feat['label_role'] = 'label_beginn'
punkte_layout.dataProvider().addFeature(basepoint_feat)
    
basepoint_feat = QgsFeature(punkte_layout.fields())
basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, (value_layoutheight * 0.50) / 1000)))
basepoint_feat['label'] = grenzbox_field_value
basepoint_feat['label_role'] = 'label_section'
punkte_layout.dataProvider().addFeature(basepoint_feat)
    
basepoint_feat = QgsFeature(punkte_layout.fields())
basepoint_feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(layoutparams_dict.layoutparam_x_start / 1000, (value_layoutheight * 0.52) / 1000)))
basepoint_feat['label'] = 'Sektion/Abschnitt:'
basepoint_feat['label_role'] = 'label_sektionabschnitt'
punkte_layout.dataProvider().addFeature(basepoint_feat)
