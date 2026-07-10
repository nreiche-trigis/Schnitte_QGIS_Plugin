

			feature_bb = next(layer_bb.getFeatures())
			fvalue_bb = feature_bb[field_bb]
			fvalue_bb_start = feature_bb[field_bb_start]
			fvalue_bb_end = feature_bb[field_bb_end]


			###########################################################################################
   
   			# creating .gpkg
			from osgeo import ogr
			path_gpkg = os.path.join(value_gpkgdir, fvalue_bb.replace(' ', '_').replace('-', '_') + '.gpkg')
			if not os.path.exists(path_gpkg):
				ogr.GetDriverByName('GPKG').CreateDataSource(path_gpkg)
    
			###########################################################################################	
      
			layoutparams_dict = layoutparams(value_layoutheight, value_layoutlength)		
    
			layer_section_original = preprocessing_section(layer_section, layer_bb)
   
			layer_section_elongated = elongation_section(layer_section_original, layer_bb)
   
			layer_section_elongated.setName(f'layer_section_elongated')
			QgsProject.instance().addMapLayer(layer_section_elongated)
   
			layer_section_iter = layer_section_elongated if check_elongation else layer_section_original
			layer_section_iter.setName(f'layer_section_iter')
			QgsProject.instance().addMapLayer(layer_section_iter)
   
			###########################################################################################

			for feature_section_iter in layer_section_iter.getFeatures():
       
				layer_section_iter_temp = QgsVectorLayer(
					f'{QgsWkbTypes.displayString(layer_section_iter.wkbType())}?crs={layer_section_iter.crs().authid()}',
					'layer_section_iter_temp', 'memory'
				)
				layer_section_iter_temp.dataProvider().addAttributes(layer_section_iter.fields())
				layer_section_iter_temp.updateFields()
				layer_section_iter_temp.dataProvider().addFeature(feature_section_iter)
    
				#############################################################################################################
    
				layer_upperedge_withattr = upperedge_withattr(layer_section_iter_temp, 
                                                       				layer_section, 
                                                           			field_section)

				layer_upperedge_withattr.setName(f'layer_upperedge_withattr')
				QgsProject.instance().addMapLayer(layer_upperedge_withattr)
    
    			############################################################################################################
       
				layer_originalvertices = originalvertices(layer_section_iter_temp, 
                                                   				layer_upperedge_withattr, 
                                                       			"vertex")
    
				layer_originalvertices.setName(f'layer_originalvertices')
				QgsProject.instance().addMapLayer(layer_originalvertices)
       
				return
    
				############################################################################################################
    
				layer_finepoints = regularpoints(layer_section_iter_temp, layer_upperedge_withattr, "fine", value_fine)
    
				layer_finepoints.setName(f'layer_finepoints')
    
    			############################################################################################################
    
				layer_coarsepoints = regularpoints(layer_section_iter_temp, layer_upperedge_withattr, "coarse", value_coarse)
    
				layer_coarsepoints.setName(f'layer_coarsepoints')
    
				############################################################################################################
    
				layer_crossingpoints = intersection(layer_section_iter_temp, layer_upperedge_withattr, layer_crossing, "crossing")
    
				layer_crossingpoints.setName(f'layer_crossingpoints')
    
    			############################################################################################################
       
				layer_topopoints = intersection(layer_section_iter_temp, layer_upperedge_withattr, layer_topo, "topo")
    
				layer_topopoints.setName(f'layer_topopoints')
    
    			############################################################################################################
       
				layer_centralpoints = intersection(layer_section_iter_temp, layer_upperedge_withattr, layer_central, "central")
    
				layer_centralpoints.setName(f'layer_centralpoints')

				############################################################################################################

				layer_allpoints = processing.run('native:mergevectorlayers', {
					'LAYERS': [
						layer_originalvertices,
						layer_finepoints,
						layer_coarsepoints,
						layer_crossingpoints,
						layer_topopoints,
						layer_centralpoints,
					],
					'CRS': None,
					'OUTPUT': 'memory:',
				})['OUTPUT']
    
				if check_longitudinal:
					ids_to_delete = [f.id() for f in layer_allpoints.getFeatures() if f['topic'] == 'central']
					if ids_to_delete:
						layer_allpoints.dataProvider().deleteFeatures(ids_to_delete)
						layer_allpoints.updateExtents()

				if check_latitudinal:
					central_count = sum(1 for f in layer_allpoints.getFeatures() if f['topic'] == 'central')
					if central_count != 1:
						raise ValueError(
							f'check_latitudinal is True, but layer_allpoints contains {central_count} '
							f'feature(s) with topic="central" — exactly 1 is required.'
						)

				############################################################################################################
    
				layer_allpoints = heightsampling(layer_allpoints, layer_dem, layer_section_iter_temp, layer_upperedge_withattr, field_diameter)
    
				############################################################################################################
    
				if check_latitudinal:
					layer_allpoints = field_centerdist(layer_allpoints)
     
     			############################################################################################################
     
				value_firstdemheight = next(
					(feat['dem_height'] for feat in layer_allpoints.getFeatures() if feat['topic'] == 'vertex'),
					None
				)
    
				value_firstupperedgeheight = next(
					(feat['upperedge_height'] for feat in layer_allpoints.getFeatures() if feat['topic'] == 'vertex'),
					None
				)
    
				value_firstloweredgeheight = next(
					(feat['loweredge_height'] for feat in layer_allpoints.getFeatures() if feat['topic'] == 'vertex'),
					None
				)
    
				value_maxdistance = max(
					(feat['distance'] for feat in layer_allpoints.getFeatures() if feat['distance'] is not None),
					default=None
				)

				vertex_feats = [f for f in layer_allpoints.getFeatures() if f['topic'] == 'vertex']
				if check_elongation:
					value_distance_firstrealvertex = vertex_feats[1]['distance']  if len(vertex_feats) >= 2 else None
					value_distance_lastrealvertex  = vertex_feats[-2]['distance'] if len(vertex_feats) >= 2 else None
				else:
					value_distance_firstrealvertex = vertex_feats[0]['distance']  if vertex_feats else None
					value_distance_lastrealvertex  = vertex_feats[-1]['distance'] if vertex_feats else None

    			############################################################################################################
    
				from collections import Counter
				value_dominantsection = Counter(
					feat[field_section] for feat in layer_allpoints.getFeatures()
					if feat['topic'] == 'vertex'
				).most_common(1)[0][0]
    
				layer_allpoints = field_offset(layer_allpoints, value_maxdistance, check_elongation)

				layer_allpoints.setName('layer_allpoints_' + value_dominantsection)
				QgsProject.instance().addMapLayer(layer_allpoints)
    
    			############################################################################################################

				layer_layout_demline = layout_demline(layer_allpoints,
															value_firstdemheight,
															value_scaleheight,
															value_scalelength,
															layoutparams_dict)

				layer_layout_upperedge = layout_upperedge(layer_allpoints,
																value_firstdemheight,
																value_firstupperedgeheight,
																value_distance_firstrealvertex,
																value_distance_lastrealvertex,
																value_scaleheight,
																value_scalelength,
																layoutparams_dict,
																field_section)

				layer_layout_loweredge = layout_loweredge(layer_allpoints,
																value_firstdemheight,
																value_firstloweredgeheight,
																value_distance_firstrealvertex,
																value_distance_lastrealvertex,
																value_scaleheight,
																value_scalelength,
																layoutparams_dict,
																field_section)

				layer_layout_crossing_circles = layout_crossing_circles(layer_allpoints,
                                												value_firstdemheight,
                                												value_firstupperedgeheight,
                                												value_distance_firstrealvertex,
                                												value_distance_lastrealvertex,
                                												value_scaleheight,
                                												value_scalelength,
                                												layoutparams_dict,
                                												check_latitudinal,
                                												field_crossing,
                                            									field_diameter)

				# ins GeoPackage speichern
				for layer, name_suffix, style_key in [
					(layer_layout_demline,          'DEM_Line',                  'DEM_Line'),
					(layer_layout_upperedge,        'UpperEdge_Line',            'UpperEdge_Line'),
					(layer_layout_loweredge,        'LowerEdge_Line',            'LowerEdge_Line'),
					(layer_layout_crossing_circles, 'CrossingsCircles_Polygons', 'CrossingCircles_Polygons'),
				]:
					layer.updateExtents()
					layer_name = value_dominantsection + '_' + name_suffix
					gpkg_options = QgsVectorFileWriter.SaveVectorOptions()
					gpkg_options.driverName = 'GPKG'
					gpkg_options.layerName = layer_name
					gpkg_options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteLayer
					QgsVectorFileWriter.writeAsVectorFormatV2(
						layer,
						path_gpkg,
						QgsProject.instance().transformContext(),
						gpkg_options
					)
					if style_key in filepaths_STYLES:
						gpkg_lyr = QgsVectorLayer(f'{path_gpkg}|layername={layer_name}', layer_name, 'ogr')
						gpkg_lyr.loadNamedStyle(filepaths_STYLES[style_key])
						gpkg_lyr.saveStyleToDatabase(layer_name, '', True, '')
						del gpkg_lyr
    
				############################################################################################################
    
				layer_layout_coarse = layout_coarse(layer_allpoints, 
															value_firstdemheight, 
															value_firstupperedgeheight,
															value_distance_firstrealvertex,
															value_distance_lastrealvertex,
															value_scaleheight,
															value_scalelength,
															layoutparams_dict,
															check_latitudinal)
    
    			############################################################################################################
       
				layer_layout_topo = layout_topo(layer_allpoints, 
														value_firstdemheight, 
														value_firstupperedgeheight,
														value_distance_firstrealvertex,
														value_distance_lastrealvertex,
														value_scaleheight,
														value_scalelength,
														layoutparams_dict,
														check_latitudinal,
              											field_topo)
    
    			############################################################################################################
       
				layer_layout_crossing = layout_crossing(layer_allpoints, 
																value_firstdemheight, 
																value_firstupperedgeheight,
																value_distance_firstrealvertex,
																value_distance_lastrealvertex,
																value_scaleheight,
																value_scalelength,
																layoutparams_dict,
																check_latitudinal,
              													field_crossing)
    
				############################################################################################################
    
				layer_layout_section = layout_section(layer_allpoints, 
                                               					value_maxdistance,
																value_firstdemheight, 
																value_firstupperedgeheight,
																value_distance_firstrealvertex,
																value_distance_lastrealvertex,
																value_scaleheight,
																value_scalelength,
																layoutparams_dict,
																check_latitudinal,
              													field_section)
          
				############################################################################################################
    
				layer_layout_fixed = layout_fixed(layer_allpoints,
														layoutparams_dict,
														value_maxdistance,
														value_scaleheight,
														value_scalelength)

				layer_layout_alllines = processing.run('native:mergevectorlayers', {
					'LAYERS': [
						layer_layout_coarse,
						layer_layout_topo,
						layer_layout_crossing,
						layer_layout_section,
						layer_layout_fixed,
					],
					'OUTPUT': 'memory:',
				})['OUTPUT']

				# ins GeoPackage speichern
				layer_layout_alllines.updateExtents()
				layer_name = value_dominantsection + '_Layout_Lines'
				gpkg_options = QgsVectorFileWriter.SaveVectorOptions()
				gpkg_options.driverName = 'GPKG'
				gpkg_options.layerName = layer_name
				gpkg_options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteLayer
				QgsVectorFileWriter.writeAsVectorFormatV2(
					layer_layout_alllines,
					path_gpkg,
					QgsProject.instance().transformContext(),
					gpkg_options
				)
				if 'Layout_Lines' in filepaths_STYLES:
					gpkg_lyr = QgsVectorLayer(f'{path_gpkg}|layername={layer_name}', layer_name, 'ogr')
					gpkg_lyr.loadNamedStyle(filepaths_STYLES['Layout_Lines'])
					gpkg_lyr.saveStyleToDatabase(layer_name, '', True, '')
					del gpkg_lyr
				