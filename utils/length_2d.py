from qgis.core import QgsFeature

def length_2d_twopints(point_start, point_end, line):
    def _geom_only(feat):
        f = QgsFeature()
        f.setGeometry(feat.geometry())
        return f

    point_start = _geom_only(point_start)
    point_end   = _geom_only(point_end)
    line        = _geom_only(line)
    
    ########################################################################

    def _assign_z(point_feat, line_feat):
        line_geom = line_feat.geometry()
        dist = line_geom.lineLocatePoint(point_feat.geometry())
        interpolated = line_geom.interpolate(dist)
        f = QgsFeature()
        f.setGeometry(interpolated)
        return f

    point_start = _assign_z(point_start, line)
    point_end   = _assign_z(point_end,   line)
    
    ########################################################################

    line_geom = line.geometry()

    dist_start = line_geom.lineLocatePoint(point_start.geometry())
    dist_end   = line_geom.lineLocatePoint(point_end.geometry())

    dist_diff = round(dist_end - dist_start, 4)

    ########################################################################

    return dist_diff

def length_2d_onepoint(point, line):
    def _geom_only(feat):
        f = QgsFeature()
        f.setGeometry(feat.geometry())
        return f

    point       = _geom_only(point)
    line        = _geom_only(line)
    
    ########################################################################

    def _assign_z(point_feat, line_feat):
        line_geom = line_feat.geometry()
        dist = line_geom.lineLocatePoint(point_feat.geometry())
        interpolated = line_geom.interpolate(dist)
        f = QgsFeature()
        f.setGeometry(interpolated)
        return f

    point = _assign_z(point, line)
    
    ########################################################################

    line_geom = line.geometry()

    dist = line_geom.lineLocatePoint(point.geometry())

    dist = round(dist, 4)

    ########################################################################

    return dist
    

