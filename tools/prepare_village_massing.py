"""Generate a geographically anchored, source-labelled *preview* of Valle buildings.

Actual DBTsped Esri SHP (.prj ETRS89/UTM33 -> explicit EPSG:6708)
provides plan footprints, ground elevation Q_TERRA and ALTEZZA_M.
Actual RAFVG DTM/DBM 0.5 m raster is used to independently check heights
and conform the base of provisional vertical walls to the bare-earth surface.
The flat preview roof is NOT a reconstructed roof, nor a measured facade.
All Unreal actors MUST have collision disabled; stable world never modified.

The output is private source-verified JSON meshes for the existing Unreal
LidarTerrainLibrary.CreateCircuitMesh editor importer, plus QA provenance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import shapefile
import shapely
from shapely.geometry import Point,shape
from shapely.geometry.polygon import orient
from pyproj import CRS,Transformer,network

from audit_mont_joanes_height_sources import parse_ascii_header,file_hash

ROOT=Path(__file__).resolve().parents[1]
SOURCES=ROOT/"results/eagle_bundle/dbtsped_env_layers_20261111_v2"
LIDAR=ROOT/"results/eagle_bundle/ellipsoid_route_20261111_v1/manifest.json"
DTM_ROOT=ROOT/"data/lidar/raw_20261020"
ORIGIN_FILE=ROOT/"terrain/world_tiles/manifest.json"
ITINERARY=ROOT/"Unreal/Content/Data/circuit_itinerary.json"
MAX_BUILDINGS=150
MAX_RADIUS=500.
MAX_VERTICES=200000


def source_crs(path:Path):
    crs=CRS.from_wkt(path.read_text(encoding="utf-8"))
    if crs.to_epsg() not in (25833,6708):
        raise ValueError("Unsupported native regional CRS")
    network.set_network_enabled(False)
    return Transformer.from_crs(crs,6708,always_xy=True,allow_ballpark=False)


def source_geometry(geo,transformer):
    geom=shape(geo)
    if not geom.is_valid:
        geom=shapely.make_valid(geom)
    if geom.is_empty:return []
    # shapely.transform supports x/y as interleaved array.
    geom=shapely.transform(geom,transformer.transform,interleaved=False)
    if geom.geom_type=="Polygon":return [geom]
    if geom.geom_type=="MultiPolygon":return list(geom.geoms)
    return []


class HeightSources:
    def __init__(self,manifest_path:Path):
        self.manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
        if (self.manifest.get("status")!="complete" or
            self.manifest.get("horizontal_crs")!="EPSG:6708" or
            self.manifest.get("vertical_datum")!="ellipsoidal"):
            raise ValueError("Missing verified ellipsoidal raster provenance")
        self.files=[]
        self.arrays={}
        for tile,data in self.manifest["tiles"].items():
            dtm=Path(data["original_dtm"]["path"])
            dbm=manifest_path.parent/data["products"]["DBM"]["relative_path"]
            if not dtm.is_file() or not dbm.is_file():
                raise FileNotFoundError("Missing original LiDAR: "+tile)
            grid=parse_ascii_header(dtm)
            self.files.append((tile,grid,dbm,data))
    def find_tile(self,e,n):
        for tile,grid,dbm,record in self.files:
            if grid.covers(e,n):return tile,grid,dbm,record
        return None
    def sample(self,role,e,n):
        found=self.find_tile(e,n)
        if found is None:return None
        tile,grid,dbm,record=found
        file=grid.path if role=="DTM" else dbm
        key=(tile,role)
        if key not in self.arrays:
            digest=record["original_dtm"]["sha256"] if role=="DTM" else record["products"]["DBM"]["sha256"]
            if file_hash(file)!=digest:
                raise ValueError(f"Modified {role} source for {tile}")
            arr=np.loadtxt(file,skiprows=6,dtype=np.float32,ndmin=2)
            if arr.shape!=(grid.rows,grid.cols):
                raise ValueError("Regional raster dimensions have changed")
            self.arrays[key]=arr
        arr=self.arrays[key]
        col=(e-grid.x_center)/grid.cell
        row=grid.rows-1-(n-grid.y_center)/grid.cell
        x=max(0,min(int(math.floor(col)),grid.cols-2))
        y=max(0,min(int(math.floor(row)),grid.rows-2))
        dx=col-x;dy=row-y
        if not(0<=dx<=1+1e-6 and 0<=dy<=1+1e-6):
            raise ValueError("Raster interpolation outside valid area")
        corner=arr[y:y+2,x:x+2].astype(float)
        if not np.isfinite(corner).all() or np.isclose(corner,grid.nodata).any():
            return None
        return float((1-dy)*((1-dx)*corner[0,0]+dx*corner[0,1])
                     +dy*((1-dx)*corner[1,0]+dx*corner[1,1]))


def layer_source_checks(folder:Path):
    meta=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    if meta.get("complete") is not True:
        raise ValueError("Regional DBTsped extraction not verified")
    checked={}
    for item in meta["components"]:
        if item["name"].startswith(("DBS_EDIFICATO.","DBS_EDIFICATOINTEGRAZIONE.",
                                     "DBS_AREASTRADALE.")):
            file=folder/item["name"]
            if file_hash(file)!=item["sha256"]:
                raise ValueError("Regional shapefile mutated: "+str(file))
            checked[item["name"]]=item["sha256"]
    if len(checked)!=15:
        raise ValueError("Missing official building, supplementary or road components")
    return checked


def building_roof_faces(polygon):
    """Exact planar constrained triangulation of real footprint (no fake roof slope)."""
    triangles=shapely.constrained_delaunay_triangles(polygon)
    out=[]
    for tri in triangles.geoms:
        if tri.area>1e-6:out.append(np.asarray(tri.exterior.coords)[:3,:2])
    if not out or abs(sum(abs(shapely.Polygon(t).area) for t in out)-polygon.area)>max(.05,polygon.area*.001):
        raise ValueError("Building roof triangles do not reproduce official footprint area")
    return out


def xy_to_game(e,n,origin):
    return (e-origin[0],origin[1]-n)


def add_mesh_piece(polygon,base_ground,roof_ellipsoidal,origin,anchor,top,wall,ground):
    """Flat roof cap at official q+h and walls seated on DTM (candidate only)."""
    points=np.asarray(polygon.exterior.coords[:-1])
    if len(points)<3:
        return False
    # Convert from EN geographic to Unreal XY, which flips winding.
    local=shapely.Polygon([xy_to_game(e,n,origin) for e,n in points])
    local=orient(local,sign=1.0)
    ring=np.asarray(local.exterior.coords[:-1],dtype=float)
    if not local.is_valid or local.area<1:
        return False
    floor=[]
    for q in ring:
        e=origin[0]+q[0];n=origin[1]-q[1]
        source=ground.sample("DTM",e,n)
        floor.append(float(source) if source is not None else base_ground)
    if roof_ellipsoidal<=max(floor)+.2:
        return False
    def vertex(x,y,z):
        return [(x-anchor[0])*100,(y-anchor[1])*100,(z-origin[2])*100]
    for i,a in enumerate(ring):
        j=(i+1)%len(ring);b=ring[j]
        if np.linalg.norm(b-a)<.05:continue
        k=len(wall["vertices_cm"])
        wall["vertices_cm"].extend((vertex(*a,floor[i]-.05),
                                     vertex(*b,floor[j]-.05),
                                     vertex(*b,roof_ellipsoidal),
                                     vertex(*a,roof_ellipsoidal)))
        wall["triangles"].extend(([k,k+1,k+2],[k,k+2,k+3]))
    for tri in building_roof_faces(local):
        # Triangle oriented CCW in mathematically reflected Unreal XY.
        if np.cross(tri[1]-tri[0],tri[2]-tri[0])<0:
            tri=tri[[0,2,1]]
        k=len(top["vertices_cm"])
        top["vertices_cm"].extend(vertex(x,y,roof_ellipsoidal) for x,y in tri)
        top["triangles"].append([k,k+1,k+2])
    return True


def build(folder:Path,radius=275.):
    if folder.exists():
        raise FileExistsError("Preserve previous village draft")
    if not (30<=radius<=MAX_RADIUS):
        raise ValueError("Review radius must be 30–500 metres")
    checks=layer_source_checks(SOURCES)
    manifest=HeightSources(LIDAR)
    world=json.loads(ORIGIN_FILE.read_text(encoding="utf-8"))
    itinerary=json.loads(ITINERARY.read_text(encoding="utf-8"))
    origin=np.asarray(world["origin_ENH_m"],dtype=float)
    if itinerary.get("build_id")!="4a05593a4282":
        raise ValueError("Source needs the verified active itinerary 4a")
    target=next(x for x in itinerary["stops"] if x["name"]=="Valle")
    stop=np.asarray(target["position_cm"])/100
    anchor=np.array([stop[0],stop[1]])
    e,n=origin[0]+anchor[0],origin[1]-anchor[1]
    transformer=source_crs(SOURCES/"DBS_EDIFICATO.prj")
    r=shapefile.Reader(str(SOURCES/"DBS_EDIFICATO.shp"),
                       encoding="utf-8",encodingErrors="replace")
    circle=Point(e,n).buffer(radius)
    roof={"vertices_cm":[],"triangles":[],"closed_surface":True}
    wall={"vertices_cm":[],"triangles":[],"closed_surface":True}
    rows=[]
    ids=set()
    ignored=[]
    for item in r.iterShapeRecords(bbox=(e-radius,n-radius,e+radius,n+radius)):
        record=item.record.as_dict()
        for part in source_geometry(item.shape.__geo_interface__,transformer):
            if not part.intersects(circle):continue
            fid=int(record["ID1"])
            if fid in ids:
                raise ValueError(f"Duplicate official DBTsped building id: {fid}")
            ids.add(fid)
            height=float(record["ALTEZZA_M"])
            base=float(record["Q_TERRA"])
            if not all(math.isfinite(q) for q in (height,base)) or not 1<=height<=40:
                ignored.append({"id1":fid,"reason":"No positive credible official height"})
                continue
            if abs(part.area-float(record["AREA_MQ"]))>max(1.,part.area*.025):
                ignored.append({"id1":fid,"reason":"Official planar area mismatch"})
                continue
            x,y=part.representative_point().coords[0]
            dtm=manifest.sample("DTM",x,y)
            dbm=manifest.sample("DBM",x,y)
            if dtm is None or dbm is None:
                ignored.append({"id1":fid,"reason":"No valid official DTM+DBM"})
                continue
            roof_z=base+height
            # Do not invent a roof slope: preserve the official ALTEZZA_M and
            # Q_TERRA as a flat *proxy*, with LiDAR recorded as independent QA.
            if not add_mesh_piece(part,base,roof_z,origin,anchor,roof,wall,manifest):
                ignored.append({"id1":fid,"reason":"No physically drawable wall above DTM"})
                continue
            rows.append({
                "official_id1":fid,
                "official_source_id":record["ID"],
                "shape_area_m2":round(part.area,4),
                "official_ground_elevation_m":base,
                "official_height_m":height,
                "roof_proxy_ellipsoidal_m":round(roof_z,3),
                "lidar_representative_dtm_ellipsoidal_m":round(dtm,3),
                "lidar_representative_dbm_ellipsoidal_m":round(dbm,3),
                "official_roof_minus_dbm_at_sample_m":round(roof_z-dbm,3),
                "official_ground_minus_dtm_at_sample_m":round(base-dtm,3),
                "shape_centroid_utm_e_n":[round(x,3),round(y,3)],
                "flat_roof_proxy_not_real_architecture":True,
                "collision_enabled":False
            })
        if len(rows)>MAX_BUILDINGS:
            raise ValueError("Exceeded safe village preview object limit")
    if len(rows)<40:
        from collections import Counter
        raise ValueError(f"Official village buildings unexpectedly missing: kept={len(rows)} ignored={Counter(x['reason'] for x in ignored)} examples={ignored[:6]}")
    for name,mesh in (("walls",wall),("roof",roof)):
        if not mesh["triangles"] or len(mesh["vertices_cm"])>MAX_VERTICES:
            raise ValueError("Missing or excessively dense mesh: "+name)
        coords=np.asarray(mesh["vertices_cm"],dtype=float)
        if not np.isfinite(coords).all():
            raise ValueError("Nonfinite regional building mesh")
        for face in mesh["triangles"]:
            a,b,c=coords[face]
            if np.linalg.norm(np.cross(b-a,c-a))<.01:
                raise ValueError("Degenerate regional building mesh triangle")
    fingerprint={
        "source_components_sha256":checks,
        "source_route_dtm_manifest_sha256":file_hash(LIDAR),
        "source_world_origin_sha256":file_hash(ORIGIN_FILE),
        "source_itinerary_sha256":file_hash(ITINERARY),
        "source_script_sha256":file_hash(Path(__file__)),
        "radius_m":radius,
        "preview_only":True
    }
    revision=hashlib.sha256(json.dumps(fingerprint,sort_keys=True).encode()).hexdigest()[:12]
    asset_folder="/Game/World/Driving/VillagePreview_"+revision
    folder.mkdir(parents=True)
    assets=[]
    for label,mesh in (("walls",wall),("roof",roof)):
        path=folder/(label+".json")
        path.write_text(json.dumps(mesh,separators=(",",":")),encoding="utf-8")
        assets.append({"id":label,"source":str(path),"sha256":file_hash(path),
                       "asset":asset_folder+"/Meshes/M_"+label,
                       "material":("/Game/World/Materials/M_Road_concrete" if label=="walls"
                                   else "/Game/World/Materials/M_Road_shoulder"),
                       "location_cm":[round(anchor[0]*100,3),round(anchor[1]*100,3),0],
                       "triangles":len(mesh["triangles"]),
                       "vertices":len(mesh["vertices_cm"]),
                       "collision_enabled":False})
    output={
        "status":"draft_geometry_generated",
        "source_layers":"Regione FVG DBTsped DBS_EDIFICATO, ETRS89 / UTM33 original transformed to EPSG:6708",
        "source_model":"DBTsped Q_TERRA+ALTEZZA_M and verified 0.5m DTM/DBM",
        "dataset_release":"Trueortofoto-derived regional DBTsped, original Eagle.fvg ZIP",
        "build_id":revision,
        "active_world_build_id":itinerary["build_id"],
        "unreal_preview_level":asset_folder+"/Maps/CircuitoGuidabile_VillagePreview",
        "source_base_level":"/Game/Maps/CircuitoGuidabile",
        "assets":assets,"records":rows,"ignored":ignored,
        "building_count":len(rows),
        "source_coverage_radius_m":radius,
        "source_utm_center":[e,n],
        "source_origin_ENH_m":origin.tolist(),
        "fingerprints":fingerprint,
        "all_preview_collisions_disabled":True,
        "roofs_are_flat_mass_proxies":True,
        "facade_windows_roof_pitches_not_verified":True,
        "runtime_world_data_modified":False
    }
    (folder/"manifest.json").write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({"output":str(folder),"build":revision,"buildings":len(rows),
        "ignored":len(ignored),"vertices":{a["id"]:a["vertices"] for a in assets},
        "triangles":{a["id"]:a["triangles"] for a in assets},
        "official_to_dtm_delta_m":[
            round(min(x["official_ground_minus_dtm_at_sample_m"] for x in rows),3),
            round(max(x["official_ground_minus_dtm_at_sample_m"] for x in rows),3)],
        "official_roof_to_dbm_delta_m":[
            round(min(x["official_roof_minus_dbm_at_sample_m"] for x in rows),3),
            round(max(x["official_roof_minus_dbm_at_sample_m"] for x in rows),3)]
        },indent=2,ensure_ascii=False))
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--radius-m",type=float,default=275.)
    args=parser.parse_args()
    build(args.output.resolve(),radius=args.radius_m)


if __name__=="__main__":
    main()
