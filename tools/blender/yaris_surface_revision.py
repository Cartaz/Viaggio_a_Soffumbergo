"""Photo-based XP210 surface revision, October 2026.

Silhouette/curvature estimates from Toyota Europe 2020 photographs and footage.
Keep the measured wheelbase, tracks, tyre radii and animation sockets unchanged.
"""
import math
import bpy
from mathutils import Vector


def install(b):
    pi, tau = math.pi, math.tau
    old_body = b.build_body
    old_interior = b.build_interior
    linear_sample = b.sample

    def sample(rows, y, index):
        # Nonuniform cubic Hermite stations: continuous tangent through each section.
        if y <= rows[0][0]:
            return rows[0][index]
        if y >= rows[-1][0]:
            return rows[-1][index]
        for j, (a, c) in enumerate(zip(rows, rows[1:])):
            if a[0] <= y <= c[0]:
                p = rows[max(j-1, 0)]
                q = rows[min(j+2, len(rows)-1)]
                h = c[0]-a[0]
                t = (y-a[0])/h
                ma = (c[index]-p[index])/(c[0]-p[0])
                mc = (q[index]-a[index])/(q[0]-a[0])
                return ((2*t**3-3*t*t+1)*a[index] + (t**3-2*t*t+t)*h*ma
                        + (-2*t**3+3*t*t)*c[index] + (t**3-t*t)*h*mc)

    b.sample = sample
    b.BODY = [(-1.87,.72,.84),(-1.73,.812,1.065),(-1.48,.854,1.12),
              (-1.2,.858,1.13),(-.83,.815,1.085),(-.38,.785,1.015),
              (.25,.783,.999),(.76,.800,.995),(1.08,.834,.969),
              (1.28,.848,.932),(1.6,.831,.847),(1.85,.768,.766),(2.07,.67,.720)]

    def side_point(side, y, t, inset=0):
        low = b.lower_edge(y)
        high = sample(b.BODY, y, 2)
        z = b.lerp(low, high, t)
        # An actual convex shoulder and recessed lower door, rather than a flat sheet.
        w = sample(b.BODY, y, 1)
        body_t=(z-.205)/max(.01,high-.205)
        section = sample([(0,-.060),(.12,-.016),(.34,-.024),
                          (.64,.008),(.83,.014),(1,0)],body_t,1)
        haunch = .012*math.exp(-((y+1.24)/.43)**2)*math.sin(pi*body_t)**2
        crease = -.006*math.exp(-((body_t-.34)/.13)**2)*math.exp(-(y/.95)**4)
        xx=min(.8725,w+section+haunch+crease-inset)
        yy=y
        if y>1.72:
            yy-=.22*(xx/.85)**2*((y-1.72)/.35)**2
        if y< -1.55:
            yy+=.23*(xx/.85)**2*((-y-1.55)/.32)**2
        return side*xx,yy,z

    b.side_point = side_point

    def side_surface(side,ya,yb,parent):
        def point(u,v):
            a,c=ya,yb
            sweep=.29*(1-v)**1.35
            if parent.name.startswith('Door_R'):
                a+=sweep
            elif parent == b.GROUP and ya < -1.5:
                c+=sweep
            return side_point(side,b.lerp(a,c,u),v)
        return b.grid('Sculpted door skin' if parent!=b.GROUP else 'Wing skin',point,max(16,int((yb-ya)*85)),24,b.M['red'],parent)

    b.surface_side=side_surface

    def delete_prefixes(prefixes):
        for o in list(bpy.context.scene.objects):
            if any(o.name == n or o.name.startswith(n+'.') for n in prefixes):
                bpy.data.objects.remove(o,do_unlink=True)

    def rounded(points, cut=.15, steps=6):
        points = [Vector(p) for p in points]
        out=[]
        for i,p in enumerate(points):
            a=p.lerp(points[i-1],cut)
            c=p.lerp(points[(i+1)%len(points)],cut)
            for j in range(steps):
                t=j/steps
                out.append(tuple((1-t)**2*a+2*(1-t)*t*p+t*t*c))
        return out

    def patch(name, boundary, material, parent=None, bulge=(0,0,0)):
        ring=[Vector(p) for p in boundary]
        center=sum(ring,Vector())/len(ring)
        verts=[tuple(center+Vector(bulge))]
        n=len(ring)
        for j in range(1,9):
            r=j/8
            verts += [tuple(center.lerp(p,r)+Vector(bulge)*(1-r*r)) for p in ring]
        faces=[(0,1+i,1+(i+1)%n) for i in range(n)]
        for j in range(7):
            a=1+j*n;c=a+n
            faces += [(a+i,c+i,c+(i+1)%n,a+(i+1)%n) for i in range(n)]
        return b.mesh(name,verts,faces,material,parent=parent)

    def strip(name, a, c, material, parent=None, nu=64, nv=10):
        return b.grid(name,lambda u,v:tuple(Vector(a(u)).lerp(Vector(c(u)),v)),nu,nv,material,parent)

    def body():
        old_body()
        delete_prefixes(['Clear side glass','Painted upper door frame','B pillar applique',
                         'C pillar','Quarter window black infill','A pillar','Interior A pillar trim',
                         'Roof gutter','Painted roof side rail','Bonnet','Bonnet to wing shoulder',
                         'Outboard lamp wing return','Bonnet shutline','Bonnet shoulder crease',
                         'Handle recess','Body colour pull handle','Mechanical lock barrel',
                         'Rolled painted arch lip','Painted sill','Scuff plate',
                         'Stock painted roof','Roof headlining','Inner door seal'])
        # Remove the old straight window gaskets, retaining all lower door shutlines.
        for o in list(bpy.context.scene.objects):
            if o.type=='MESH' and o.name.startswith('Perimeter seal'):
                if (o.parent and o.parent.name.startswith('Door_')) or min((o.matrix_world@v.co).z for v in o.data.vertices) > .96:
                    bpy.data.objects.remove(o,do_unlink=True)
        b.GROUP=bpy.data.objects['Body']
        def roof(u,v):
            y=b.lerp(-1.18,.29,u);x=2*v-1
            w=sample([(-1.18,.625),(-.9,.668),(-.35,.685),(.05,.675),(.29,.635)],y,1)
            return (x*w,y,1.5-.046*x*x-.027*(2*u-1)**4)
        o=b.grid('Stock painted roof',roof,48,48,b.M['red'])
        o.modifiers.new('Steel roof','SOLIDIFY').thickness=.012
        b.grid('Roof headlining',lambda u,v:(roof(u,v)[0]*.98,roof(u,v)[1],roof(u,v)[2]-.026),32,32,b.M['headliner'])
        for s in [-1,1]:
            b.tube('Recessed roof channel',[roof(i/60,0 if s<0 else 1) for i in range(61)],.003,b.M['gap'])
            # The side glass has a raised rear belt and a continuous rounded roofline.
            front=[(-.363,1.024),(.74,1.006),(.65,1.122),(.38,1.345),(.19,1.416),(-.35,1.449)]
            rear=[(-.435,1.035),(-1.045,1.124),(-1.185,1.196),(-1.11,1.320),(-.90,1.417),(-.435,1.451)]
            for is_front,yz in [(True,front),(False,rear)]:
                parent=bpy.data.objects['Door_'+('F' if is_front else 'R')+('L' if s<0 else 'R')]
                ya,yb=(-.38,.784) if is_front else (-1.225,-.386)
                def door_edge(y,t):
                    if not is_front and abs(y-ya)<.0001:
                        y+=.29*(1-t)**1.35
                    p=side_point(s,y,t)
                    return (p[0]+s*.0017,p[1],p[2])
                edge=[door_edge(ya,i/64) for i in range(65)]
                edge += [door_edge(b.lerp(ya,yb,i/64),1) for i in range(1,65)]
                edge += [door_edge(yb,1-i/64) for i in range(1,65)]
                edge += [door_edge(b.lerp(yb,ya if is_front else ya+.29,i/64),0) for i in range(1,64)]
                b.tube('Recessed door shutline',edge,.0017,b.M['gap'],True,parent=parent)
                def sideglass(y,z):
                    return (s*(.795-.265*(z-1)+.008*math.exp(-((y+.65)/.65)**2)),y,z)
                boundary=rounded([sideglass(y,z) for y,z in yz],.14,8)
                patch('Curved clear side glass',boundary,b.M['glass'],parent,(s*.007,0,0))
                b.tube('Flush window rubber',boundary,.009,b.M['black'],True,parent=parent)
                # Paint forms a broad blended rail above the glazing, not a raised rod.
                upper=[sideglass(y,z+.027) for y,z in yz]
                for i in range(2,len(yz)-1):
                    a=boundary[i*8];c=boundary[(i+1)*8]
                if not is_front:
                    by=rounded([sideglass(-.45,1.036),sideglass(-.384,1.026),sideglass(-.384,1.452),sideglass(-.45,1.449)],.05,4)
                    patch('B pillar satin applique',by,b.M['black'],parent,(s*.003,0,0))
                yy=-.20 if is_front else -.95
                zz=sample(b.BODY,yy,2)-.048
                xx=s*(sample(b.BODY,yy,1)+.013)
                b.ell('Pull handle recess',(.012,.095,.024),(xx,yy,zz),b.M['red_dark'],parent)
                b.box('Flush body colour pull handle',(.026,.149,.019),(xx+s*.007,yy,zz+.008),b.M['red'],.009,parent=parent)
            # Broad smoothly swept C pillar, with integral shoulder below.
            patch('Swept C pillar',rounded([(s*.688,-.90,1.449),(s*.625,-1.18,1.427),
                  (s*.698,-1.723,1.062),(s*.823,-1.42,1.109),
                  (s*.766,-1.245,1.215),(s*.718,-1.10,1.335)],.08,10),b.M['red'],bulge=(s*.008,0,0))
            # A pillar joins the windscreen edge to the door opening with a surface ribbon.
            strip('Swept A pillar',lambda u:(s*b.lerp(.787,.631,u),b.lerp(.86,.28,u),b.lerp(.985,1.426,u)),lambda u:(s*b.lerp(.813,.675,u),b.lerp(.76,.18,u),b.lerp(1.005,1.453,u)),b.M['red'],nu=42)
            b.tube('Painted A pillar return',[(s*.785,.84,.997),(s*.739,.68,1.14),(s*.68,.46,1.33),(s*.638,.28,1.426)],.022,b.M['red'])
            # Smooth roof edge panels connect the curved windows with the crown.
            strip('Roof side shoulder',lambda u:roof(u,0 if s<0 else 1),lambda u:(s*sample([(-1.18,.64),(-.9,.688),(-.35,.689),(.18,.681),(.29,.655)],b.lerp(-1.18,.29,u),1),b.lerp(-1.18,.29,u),sample([(-1.18,1.415),(-.9,1.424),(-.35,1.452),(.18,1.425),(.29,1.394)],b.lerp(-1.18,.29,u),1)),b.M['red'])
            for yy in [-1.28,1.28]:
                # Flattened rolled wheel lip, all painted; no SUV-like arch cladding.
                def arch(u,v):
                    a=u*pi;r=.350+v*.025
                    y=yy+r*math.cos(a);z=.31045+r*math.sin(a)
                    top=sample(b.BODY,y,2);t=(z-b.lower_edge(y))/max(.01,top-b.lower_edge(y))
                    x=abs(side_point(s,y,max(0,min(1,t)))[0])+.006*(1-v)
                    return s*x,y,z
                b.grid('Integral rolled wheel arch',arch,80,6,b.M['red'])
            b.box('Rounded body sill',(.086,1.72,.052),(s*.772,-.13,.231),b.M['red'],.024)
            strip('Rear quarter wrap',lambda u:side_point(s,-1.87,u),
                  lambda u:(s*b.lerp(.72,.71,u),sample([(0,-1.73),(.36,-1.75),(.7,-1.82),(1,-1.82)],u,1),b.lerp(.205,.92,u)),b.M['red'])
        # A gently domed bonnet with two broad pressed creases and matching wings.
        def hood(u,v):
            y=b.lerp(.82,2.035,u);x=2*v-1
            w=sample([(.82,.774),(1.45,.793),(1.59,.790),(1.84,.625),(1.963,.402),(2.035,.39)],y,1)
            z=sample(b.BODY,y,2)+.027+.019*(1-x*x)
            z+=.014*math.exp(-((abs(x)-.67)/.095)**2)*math.sin(pi*u)
            return x*w,y-.025*x*x*u,z
        b.grid('Bonnet',hood,64,56,b.M['red'])
        for s in [-1,1]:
            strip('Continuous bonnet shoulder',lambda u:hood((b.lerp(.82,1.55,u)-.82)/1.215,0 if s<0 else 1),lambda u:side_point(s,b.lerp(.82,1.55,u),1),b.M['red'])
            strip('Lamp outboard wing return',lambda u:(s*sample([(1.55,.81),(1.622,.800),(1.946,.581),(1.963,.416),(2.035,.413)],b.lerp(1.55,2.035,u),1),b.lerp(1.55,2.035,u),sample([(1.55,.85),(1.622,.836),(1.946,.750),(1.963,.736),(2.035,.733)],b.lerp(1.55,2.035,u),1)),lambda u:side_point(s,b.lerp(1.55,2.035,u),1),b.M['red'])
        b.tube('Bonnet nose shutline',[hood(1,i/64) for i in range(65)],.0015,b.M['gap'])

    def front():
        # Boundary loops match the trapezoidal Toyota opening and wrap into wings.
        outer=[(-.39,.732),(-.80,.758),(-.846,.62),(-.847,.365),(-.80,.195),(-.38,.18),(.38,.18),(.80,.195),(.847,.365),(.846,.62),(.80,.758),(.39,.732)]
        inner=[(-.23,.68),(-.43,.659),(-.55,.553),(-.62,.408),(-.43,.288),(-.355,.198),(.355,.198),(.43,.288),(.62,.408),(.55,.553),(.43,.659),(.23,.68)]
        def frontpt(p):
            x,z=p
            return x,2.07-.22*(abs(x)/.85)**2-.035*((z-.46)/.4)**2,z
        # Curved ring corners and corresponding quads avoid a faceted polygon rim.
        ao=rounded([frontpt(p) for p in outer],.26,9)
        ai=rounded([frontpt(p) for p in inner],.22,9)
        n=len(ai);verts=[]
        for k in range(9):
            t=k/8
            for a,c in zip(ao,ai):
                p=Vector(a).lerp(Vector(c),t);p.y+=.026*math.sin(pi*t)
                verts.append(tuple(p))
        faces=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(8) for i in range(n)]
        b.mesh('Wrapped front bumper',verts,faces,b.M['red'])
        patch('Recessed grille backing',[(x,y-.037,z) for x,y,z in ai],b.M['black'])
        b.tube('Recessed grille perimeter',ai,.009,b.M['black'],True)
        for z,w in [(.23,.36),(.27,.40),(.31,.46),(.35,.53),(.39,.59),(.43,.60),(.47,.58),(.51,.56),(.55,.52),(.59,.48),(.63,.44),(.66,.37)]:
            b.tube('Horizontal grille blade',[(x,2.063-.22*(abs(x)/.85)**2,z) for x in [b.lerp(-w,w,i/32) for i in range(33)]],.0045,b.M['grille'])
        b.box('Front plate crossmember',(.91,.027,.10),(0,2.073,.442),b.M['black'],.023)
        b.box('Front plate plinth',(.545,.024,.124),(0,2.091,.442),b.M['black'],.008)
        b.textured_quad('Front display plate',[(.26,2.106,.389),(-.26,2.106,.389),(-.26,2.106,.499),(.26,2.106,.499)],b.M['plate'])
        patch('Sculpted emblem nose',rounded([(-.4,2.014,.743),(-.20,2.065,.76),(0,2.078,.77),(.20,2.065,.76),(.4,2.014,.743),(.20,2.06,.684),(0,2.082,.668),(-.2,2.06,.684)],.18),b.M['red'],bulge=(0,.014,0))
        b.oval_logo((0,2.098,.721),1.10)
        for s in [-1,1]:
            p=[(s*.405,1.973,.746),(s*.53,1.939,.707),(s*.724,1.73,.738),(s*.792,1.616,.788),(s*.79,1.593,.876),(s*.63,1.847,.833)]
            ring=rounded(p,.18,8)
            patch('LED headlamp black housing',ring,b.M['black'])
            ctr=sum((Vector(x) for x in ring),Vector())/len(ring)
            patch('Headlamp reflector',[tuple(ctr+(Vector(x)-ctr)*.87+Vector((0,.004,0))) for x in ring],b.M['chrome'])
            patch('Headlamp clear cover',[(x,y+.018,z) for x,y,z in ring],b.M['lampglass'],bulge=(0,.008,0))
            guide=[(s*.445,1.974,.742),(s*.53,1.944,.727),(s*.696,1.765,.751),(s*.768,1.652,.792),(s*.772,1.628,.849)]
            b.tube('LED daytime guide',guide,.008,b.M['drl'])
            for i in range(3):
                b.ell('LED projector optic',(.026,.013,.028),(s*(.54+i*.064),1.925-i*.084,.762+i*.018),b.M['lens'])
            fog=rounded([(x,2.07-.22*(abs(x)/.85)**2+.033,z) for x,z in [(s*.66,.283),(s*.788,.285),(s*.79,.527),(s*.75,.567),(s*.72,.37)]],.22)
            patch('Recessed fog lamp surround',fog,b.M['black'],bulge=(0,-.006,0))
            b.rod('LED fog lamp bezel',(s*.735,1.943,.328),(s*.735,1.951,.328),.035,b.M['black'])
            b.rod('LED fog lamp',(s*.735,1.951,.328),(s*.735,1.957,.328),.025,b.M['lens'])
        b.tube('Front lower black lip',[(-.78,1.88,.196),(-.36,2.04,.182),(0,2.055,.181),(.36,2.04,.182),(.78,1.88,.196)],.009,b.M['black'])

    def rear():
        hatch=b.empty('Hatch',(0,-1.16,1.439),b.CAR);hatch['open_angle_rad']=-1.05
        def screen(u,v):
            x=2*v-1
            return x*b.lerp(.587,.698,u),b.lerp(-1.19,-1.723,u)-.025*(1-x*x),b.lerp(1.427,1.062,u)+.014*(1-x*x)
        b.grid('Heated rear glass',screen,32,40,b.M['glass'],hatch)
        edge=[screen(0,i/40) for i in range(41)]+[screen(i/32,1) for i in range(1,33)]+[screen(1,1-i/40) for i in range(1,41)]+[screen(1-i/32,0) for i in range(1,32)]
        b.tube('Rear window frit',edge,.014,b.M['black'],True,parent=hatch)
        for j in range(1,10):
            b.tube('Heater trace',[(x,y-.002,z) for x,y,z in [screen(j/11,i/32) for i in range(33)]],.00065,b.M['heater'],parent=hatch,sides=4)
        # The black bridge rises in the centre and sweeps down under both lamps.
        def bridge(u,v):
            x=b.lerp(-.795,.795,v);q=abs(x)/.795
            top=1.087+.015*(1-q*q)
            bottom=sample([(0,1.0),(.35,.998),(.58,.905),(.83,.904),(1,.985)],q,1)
            return x,-1.825+.16*q**3-.018*math.sin(pi*u),b.lerp(bottom,top,u)
        b.grid('Swept gloss tail lamp bridge',bridge,16,80,b.M['gloss'],hatch)
        def skin(u,v):
            x=2*v-1;w=b.lerp(.708,.623,u)
            z=b.lerp(1.018,.570,u)+.022*x*x
            y=-1.855+.068*abs(x)**4+.035*u-.028*math.sin(pi*u)
            # Wide shallow stamped plate recess, rounded into the outer tailgate.
            y+=.023*math.exp(-(x/.53)**6)*math.exp(-((u-.53)/.30)**4)
            return x*w,y,z
        b.grid('Curved tailgate outer skin',skin,40,64,b.M['red'],hatch)
        lower=[skin(1,i/64) for i in range(65)]
        b.tube('Tailgate lower shutline',lower,.0022,b.M['gap'],parent=hatch)
        for s in [-1,1]:
            b.tube('Tailgate side shutline',[(s*.716,-1.78,1.062),(s*.715,-1.824,.96),(s*.686,-1.839,.74),(s*.64,-1.818,.595),(s*.59,-1.82,.573)],.002,b.M['gap'],parent=hatch)
        b.oval_logo((0,-1.855,1.044),1.1,'rear',hatch)
        b.tube('Rear wiper',[(.14,-1.754,1.111),(0,-1.77,1.14),(-.33,-1.734,1.161)],.006,b.M['black'],parent=hatch)
        # Curved spoiler integrates into the roof shoulder.
        spoiler=b.grid('Integrated rear spoiler',lambda u,v:(b.lerp(-.65,.65,v),b.lerp(-1.17,-1.35,u),1.464-.027*(2*v-1)**2-.013*u),16,40,b.M['red'],hatch)
        spoiler.modifiers.new('Spoiler thickness','SOLIDIFY').thickness=.022
        b.box('High mounted brake lamp',(.32,.015,.012),(0,-1.347,1.447),b.M['brake'],.005,parent=hatch)
        b.box('Tailgate latch',(.12,.017,.012),(0,-1.864,.918),b.M['black'],.005,parent=hatch)
        b.rod('Reverse camera lens',(.09,-1.859,.916),(.09,-1.873,.916),.007,b.M['lens'],parent=hatch)
        for s in [-1,1]:
            ring=rounded([(s*.51,-1.807,1.087),(s*.743,-1.755,1.10),(s*.82,-1.636,1.079),(s*.812,-1.678,.977),(s*.74,-1.776,.914),(s*.53,-1.828,.928)],.22,8)
            patch('Rear lamp housing',ring,b.M['black'],hatch)
            guide=rounded([(s*.53,-1.834,1.072),(s*.752,-1.771,1.08),(s*.792,-1.679,1.056),(s*.777,-1.728,.977),(s*.713,-1.803,.944),(s*.55,-1.848,.950)],.24,7)
            # Open inner C-shaped light guide, not an angular red polygon.
            b.tube('Red LED light guide',guide[:-7],.012,b.M['brake'],parent=hatch,sides=10)
            for z in [1.025,.993]:
                b.tube('Rear clear optical band',[(s*.55,-1.84,z),(s*.70,-1.799,z+.006)],.009,b.M['lens'],parent=hatch)
        def bumper(u,v):
            x=2*v-1;q=abs(x)
            lower=sample([(0,.475),(.60,.475),(.76,.43),(.88,.205),(1,.205)],q,1)
            z=b.lerp(lower,.69,u)
            y=-1.855+.21*q**4-.012*math.sin(pi*u)
            return x*.835,y,z+.012*q*q
        b.grid('Wrapped rear bumper',bumper,32,80,b.M['red'])
        valance=rounded([(-.735,-1.748,.21),(-.633,-1.825,.438),(-.50,-1.858,.475),(.50,-1.858,.475),(.633,-1.825,.438),(.735,-1.748,.21)],.19,10)
        patch('Recessed rear valance',[(x,y-.018,z) for x,y,z in valance],b.M['black'],bulge=(0,-.020,0))
        for s in [-1,1]:
            lens=rounded([(s*.61,-1.834,.377),(s*.666,-1.797,.405),(s*.727,-1.755,.237),(s*.68,-1.795,.239)],.15)
            patch('Rear angled reflector',lens,b.M['brake'])
            b.box('Boot inner quarter trim',(.16,.63,.32),(s*.57,-1.24,.47),b.M['trim'],.04)
        b.box('Rear plate recess',(.565,.022,.136),(0,-1.849,.796),b.M['black'],.017,parent=hatch)
        b.textured_quad('Rear display plate',[(-.26,-1.863,.741),(.26,-1.863,.741),(.26,-1.863,.851),(-.26,-1.863,.851)],b.M['plate'],hatch)
        b.box('Load floor',(1,.68,.035),(0,-1.39,.381),b.M['cloth'],.02)
        b.box('Parcel shelf',(1.05,.49,.023),(0,-1.20,.981),b.M['cloth'],.02)

    def interior():
        old_interior()
        b.GROUP=bpy.data.objects['Interior']
        delete_prefixes(['Dashboard upper soft touch','Dashboard lower fascia'])
        def upper(u,v):
            x=b.lerp(-.695,.695,u)
            y=sample([(0,.390),(.2,.421),(.5,.57),(.8,.73),(1,.78)],v,1)
            z=sample([(0,.849),(.2,.92),(.5,.952),(.8,.957),(1,.94)],v,1)
            z+=.025*math.exp(-((x+.37)/.22)**2)*math.sin(pi*v)
            z-=.030*(abs(x)/.695)**4
            y+=.025*(abs(x)/.695)**3
            return x,y,z
        b.grid('Sculpted soft dashboard',upper,64,32,b.M['soft'])
        b.grid('Swept lower dashboard fascia',lambda u,v:(b.lerp(-.66,.66,u),.411+.018*math.sin(pi*v)+.018*(2*u-1)**2,b.lerp(.665,.852,v)),64,24,b.M['trim'])
        b.box('Passenger recessed dashboard shelf',(.45,.085,.018),(.384,.386,.838),b.M['black'],.008)
        b.CAR['surface_revision']='0.2 — photo and motion reference study; not CAD'

    b.build_body=body;b.build_front=front;b.build_rear=rear;b.build_interior=interior
