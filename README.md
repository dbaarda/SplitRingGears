# SplitRingGears

Tools and tests for Split Ring Planetary Gear systems.

To use high-speed motors for slow/precise tasks like 3DPrinter extruders you
need efficient and small gearboxes. Split Ring Planetary Gears look promising
for small/light gearboxes with very high ratios and low backlash.

## Gears

https://en.m.wikipedia.org/wiki/Involute_gear

Involute gears have several attributes to fully define the gear geometry, but
many of them have common defaults or only only need to be specified for
paticular types of gears;

1. Gear type(spur, ring, bevel, worm, etc): there are many gear variants for
   special cases. We will focus on parallel-shaft spur and ring gears.

2. Teeth type(straight, helical, herringbone, spiral, etc): Like gear type,
   there are many special variants of teeth types, and many of them are only
   applicable to particular gear types. We will focus on straight, helical,
   and herringbone teeth.

3. Number of teeth (T or z): the number of teeth around the full circumferance.

4. Module (m or M): the tooth width measured in mm of pitch diameter per tooth.

5. Pressure angle (a): tooth profile shape defined by the angle between the
   circumfrence tangent and the meshed driving force. A high pressure angle
   gives a stronger tooth that is wider at the base. A low pressure angle
   gives better power transmission and less force on the bearings. Common
   values in order of popularity are 20deg, 14.5deg, 25deg.

6. Addendum coefficient (ha): the height/module ratio of the tooth's tip above
   the pitch diameter (or below for a ring gear). This is not normally
   specified as the common default is 1.0.

7. Dedendum coefficient (hf): the height/module ratio of the tooth's root
   below the pitch diameter (or above for a ring gear). This is not normally
   specified as the common default is 1.25.

8. Gear width (b): the thickness of the gear. This is not always explicitly
   specified because it doesn't affect many of the important attributes of the
   gear, but it does affect gear strength and efficiency.

9. Helix angle (B): the angle between the tooth center-line at the
   pitch-circle and the rotation axis. Note that the helix angle of
   the tooth changes with radius which is why this is defined for the
   pitch-circle. This is only specified for helical gears and is 0deg for
   normal spur gears.

Note that it is also fairly common to use "adjusted profiles" with various
modifications to the tooth profile for things like reducing tooth-tip loads,
reduce undercutting during machining, avoid burrs, add backlash, etc.

https://drivetrainhub.com/notebooks/gears/geometry/Chapter%202%20-%20Spur%20Gears.html

These parameters give you important attributes like;

1. pitch diameter: `D=m*T` the effective "wheel" diameter of the gear, where
   tooth-width equals tooth gap, assuming no additional gap for backlash. The
   center distance between two meshed gears is half the sum of their pitch
   diameters.

   https://evolventdesign.com/pages/blank-calc?srsltid=AfmBOoqIeC1GeN0xRCCzShE4golEJItWD8LYPrN6MvdKhPSl6ZD1NvbX#google_vignette
   https://en.wikipedia.org/wiki/Involute

2. base diameter: `Db = D*cos(a)` the effective "spool size" of the gear which
   defines the length-of-travel along the line of action (the line where gears
   touch as they rotate) with rotation.

3. tooth shape: the angle `ay` between the tooth surface and the radius
   line `Ry` to that surface is `ay = cos(Rb/Ry)`.

2. inner diameter: `Dint=m*(T+2*hf)` (root diameter) for an external spur gear, or `Dint=m*(T-2*ha)`
   (tip-diameter) for an internal ring gear. Note the teeth stick out an
   "addendum" `ha*m` from the pitch line.

3. outer diameter: `Dext=m*(T+2*ha)` for an external gear, or `Dext=m*(T-2*hf)`
   for an internal gear. Note the tooth root's  "dedendum" is cut `hf*m`
   deeper than the pitch line.

### Gear Meshing

Gears need to have the same module, same pressure angle, and opposite helix
angle to mesh correctly. Also the dedendum must be larger than the addendum so
the teeth-tips have suffient clearance. Note that this places no constraints
on the gear sizes, so provided these tooth-geometry parameters are compatible,
gears of any size will mesh correctly with gears of any other size.

The gear profile is very forgiving to slight errors in gear placement. Gears
that are placed slightly too far apart so their pitch-circles don't touch will
behave exactly the same as gears with a slightly larger pressure angle with
extra backlash, but the gear ratio is exactly the same.

If meshing gears have a coprime number of teeth, then every tooth of both
gears will mesh with every tooth of the other gear. This can reduce and spread
wear out evenly, and is called a "hunting tooth" design.

### Normal vs Transverse parameters

In a helical gear the tooth geometry parameters `m` and `a` can be defined in
the plane perpendicular to the rotation axis (transverse), or in the plane
perpendicular to the tooth's helix (normal). For non-helical spur gears
(B=0deg) these are identical, but as the helix angle increases, the transverse
angled slice across the tooth's helical profile makes the tooth narrower, with
a smaller `m` and `a`.

https://drivetrainhub.com/notebooks/gears/geometry/Chapter%203%20-%20Helical%20Gears.html

Traditionally the gear tooth profile was defined by the tooth cutting tool
profiles, and since the cutting line is along the helix angle, the cutting tool
profile defined the helical profile, so teeth geometry was specified using
normal parameters.

However, many important attributes and characteristics of gears depend on the
transverse profile. Critically the gear diameter depends on the transverse
module, so if you specify the tooth geometry using normal module, the gear
diameter changes when you change the helix angle. Also the efficiency and
forces acting on gears are highly dependent on the transverse pressure angle,
so many of the equations involved are simplified by using transverse
parameters.

3D Printing means creating gears with arbitrary modules and pressure angles is
easy, so it removes the need to specify tooth geometry in the normal plane. So
we will use transverse m and a unless explicitly specified otherwise.

### Value Directions

Values for torques, forces, and angles are directional relative to a frame of
reference. The frame of reference we use is looking down on the gears spinning
with their axis pointing up, and use the right-hand-rule for defining how the
different directions are related;

* all angles are +ve counter-clockwise with their axis +ve direction pointing
  at the viewpoint.
* Axial directions are +ve up.
* Radial directions are +ve away from the axis.
* Transverse directions are +ve counter-clockwise.

The exception is tooth-height offsets, which are always +ve towards the tooth
tip for both spur and ring gears.

Note: It might be worth changing the definition of direction for tooth-height
offsets so they they are also +ve in the radial direction. This could simplify
some things, and would remove the need for a special attribute to identify
ring vs spur gears. Instead a ring gear would be any gear where ha < 0 < hf,
and a spur gear would be one where hf < 0 < ha.

### Attribute Symbols

There are many different conventions for the symbols used for gear attributes
and parameters. Most make extensive use of greek symbols, which complicates
using them in ASCII text formats. We use the following convention which
attempts to merge the most common conventions, using the closest shaped ASCII
letter for any greek symbols provided they don't clash. Each symbol is a
prefix character indicating the attribute type, with zero or more suffixes to
clarify the specific variant or application of the symbol.

We use these prefixes;

* z is number of teeth
* m is a module
* a is a pressure angle
* B is a helix angle
* b is a tooth face width
* h is a tooth height factor
* s is a tooth thickness factor
* D is a diameter
* R is a radius
* p is a pitch
* c is a center-distance
* x is a profile shift
* L is a contact path length
* E is a contact ratio
* C is a tooth face contact line length
* T is a torque
* F is a force
* V is a linear velocity
* P is a power
* n is an efficiency ratio
* u is a friction coefficient
* w is an angular speed in rad/sec
* N is an angular speed in rpm
* j is a backlash angle
* r is a gear ratio (input/output speed)
* d is a delta or change (placed before another type of prefix).

and these suffixes;

* no suffix or t for transverse parameters (counter-clockwise direction of rotation)
* x for axial parameters (upward direction of axis of rotation)
* r for radial parameters (outwards direction from the axis)
* n for normal parameters (counter-clockwise direction perpendicular to tooth helix)
* O for angle parameters (counter-clockwise)
* a is addendum (tooth tip) or front (tooth counter-clockwise side) related
* f is dedendum (tooth root) or back (tooth clockwise side) related
* b is base circle related
* p or no suffix for pitch-circle related
* h is helix related
* 1,2 is for gear1,gear2
* 12 is for a mesh from gear1 to gear2
* i is an input
* o is an output
* min/max/avg are a minimum, maximum, or average
* sum is a sum.

This gives values like;

* D pitch circle diameter (transverse)
* Db base circle diameter (transverse)
* Da addendum diameter (transverse)
* Df dedendum diameter (transverse)
* R pitch radius
* Rb base radius
* Ra addendum (tip) radius
* Rf dedendum (root) radius
* pt transverse pitch
* pb transverse base pitch
* pn normal pitch
* pbn normal base pitch
* ph helix pitch length
* px helix axial pitch
* m is transverse module (tooth profile on the side of gear)
* mn normal module (tooth profile as cut across the helix)
* Lt is the transverse contact path length
* La is the transverse addendum contact path length.
* Lhavg is the average helix contact length (tooth face contact length).
* Lhmin  is the minimum helix contact length (tooth face contact length).
* Lxavg is the average axial contact length (face contact length along the
width of the gear).
* Lxmin is the minimum axial contact length (tooth face contact length).
* dc is a change in center offset.

And there are standard relationships between these values like;

* Dp = m*z
* Db = Dp*cos(a)
* Rp = pi*z/2
* Rb = Rp*cos(a)
* Ra = Rp + ha*m = (z/2+ha)*m
* Rf = Rp - hf*m = (z/2-hf)*m
* m = D/z
* mn = m*cos(B)
* Bb = atan(Db/Dp*tan(B)) = atan(cos(a)*tan(B))
* pt = pi*Dp/z = pi*m
* ph = pi*Dp/tan(B)
* px = pi*mn*cos(an)/sin(Bb) = pi*mn/sin(B) = pt/tan(B) = pi*m/tan(B) = ph/z
* pn = pt*cos(B)
* pb = pi*Db/z = pi*mn = pi*m*cos(a)
* pbn = pi*D*cos(a)/z = pi*mn*cos(an)
* an = atan(tan(a)*cos(B))
* a = atan(tan(an)/cos(B))

### Attribute Units

Traditionally most gear length attributes are specified in mm and angles in
degrees. We stick to that convention and always use mm for lengths and degrees
for angles unless explicitly specified. Rotation speeds are normally specified
in rpm, but using radians per second makes all the equations much simpler so
we use rad/s and explicitly convert to/from rpm necessary. Note using radians
for angles would also simplify the equations and be more consistent, but using
degrees is a very strong convention and they are easier to visualize. For
forces we use N. These units are around the right scale for most gears, and
can be summarized and naturally extended to using the following units;

* Length: mm
* Angle: deg
* Force: N
* Speed: rad/s
* Velocity: mm/s
* Torque: mN.m
* Power: mW

Note: It might be worth switching to using rad for all angles internally, and
convert to/from deg for angles and to/from rpm at the UI level. This would
simplify some things internally.


## Planetary Gearbox

TODO: change all of this to use the defined parameter naming convention.

https://en.wikipedia.org/wiki/Epicyclic_gearing

Requires the sum of sun and ring gear teeth to be an integer multiple of the number of
planet gears:

```python
#  Np = number of evenly spaced planet gears.
#  Ts,Tp,Tr = sun planet and ring gear teeth.
#  Ds,Dp,Dr = diameter of sun,planet, and ring gear.
(Ts + Tr) % Np = 0
```

We also require that the sun gear is in the centre, and the planets can fit
around it, so the ring diameter is equal to the sun diameter plus two planet
diameters;

```python
  Tr = Ts + 2*Tp
```

Note that since Tp is integer, this means `Tr - Ts` must be even, which is the
same as also requiring Ts+Tr be even, or that Ts and Tr are either both odd or
both even. So we can express this constraint in various ways;

```python
  (Ts + Tr) % Np = 0     # (1) the original constraint for gear meshing.
  (Ts + Tr) % 2 = 0      # (2) the both even or odd constraint.
  2*(Ts + Tp) % Np = 0   # writing (1) with Ts and Tp implying (2)
  (Ts + Tr) % (Np * 2^(Np%2)) # combining (1) and (2) for mod Np*2 if necessary.
```

These can be used in three different ways to use these for different gear
ratios;

* carrier locked, ratio of sun to ring is -Ts/Tr
* ring locked, ratio of of sun to carrier is Ts/(Ts+Tr)
* sun locked, ratio of carrier to ring is (Ts+Tr)/Tr

Example (used by Orbiter2.0 extruder):

```python
sun gear input, carrier output.
Np = 3
m = 0.5
Ts = 10
Tr = Np*20 - Ts = 62
Tp = (Tr-Ts)/2 = 26
Dr = 31mm
Ws:Wc = Ts:Ts+Tr = 1:7.2
```

Starting with an assembly position with planets numbered 0..Np-1
anti-clockwise with planet0 meshing with phase=0 to the ring on the on the
right hand side, each planet will mesh with the ring with an increasing
phase-offset measured in fractions of a tooth-pitch between [0,1) of;

```python
Pp = Tr/Np%1
   = (Tr%Np)/Np
   = (-Ts%Np)/Np   # since (Ts+Tr)%Np=0
```

Note that if `Ts%Np=1`, then each planet will be engaging the sun `1/Np` of a
"tooth phase" offset from each other. In general, if `Tr` and `Np` is coprime,
then every planet will engage with the ring and sun gear with a different
phase, and thus engage/disengage at different times. This should ensure
smoother tooth loading for less noise and wear, and might combine for less
backlash. However it does mean the loads are not perfectly symetrical, which
might induce extra oscilations and cause more bearing wear.

Alternatively if `Np` is a factor of `Tr`, then all planets engage the ring (and
sun) with the same phase angle, making the loads perfectly symetrical, which
should reduce the bearing loads.

A compromise would be to have only opposite side planets mesh with the same
phase. For even `Np`, this would mean having `gcd(Tr,Np)=2`. In the general case
it works out as `min(Tr*(Np//2)%Np,-Tr*(Np//2)%Np)<=1 and gcd(Tr,Np)<=2`

These result in various hard and optional constraints for the gear sizes. Hard
constraints are;

* **rsm** (ring and sun mesh): `(Tr+Ts) % Np = 0`. The ring and sun both mesh
  correctly with with the planets. This is not required if the sun (or ring)
  gear is removed. It ensures that the ring and sun gear teeth align correctly
  to mesh with the planets at each planet position.

* **pgs** (planetry gear size): `Tr = Ts + 2*Tp`. The gears all touch and are
  centered around the sun. If you don't have a sun gear this still applies
  with Ts being the middle gap size. This can possibly be ignored for strange
  eccentric gear arrangements.

* **rps** (ring and planet size): `(Tr-Tp)*sin(pi/Np) > Tp+2` or
  `(Ts+Tp)*sin(pi/Np) > Tp+2`. The planets fit within the ring and around the
  sun without touching each other.  Note when Np=2 this implies a minimum Ts
  of 2, which is the gap needed to ensure the planets don't touch even without
  a sun gear. This can be bypassed by offsetting the planets so they are on
  different planes.

Additional optional constraints are;

* **rpc** (Tr and Tp are coprime): `iscoprime(Tr,Tp)`. Every tooth of the ring
  meshes with every tooth of the planet during rotation. This spreads and
  smooths out the gear wear, improving gear endurance.

* **psc** (Tp and Ts are coprime): `iscoprime(Tp,Ts)`. Every tooth of the
  planet meshes with every tooth of the sun during rotation. This spreads and
  smooths out the gear wear, improving gear endurance.

* **rnc** (Tr and Np are coprime): `iscoprime(Tr,Np)`. Every planet engages
  the ring (and sun) with a different phase. Note since **rsm** means
  `(Tr+Ts)%Np=0`, this means Ts and Np are also coprime. This means the teeth
  of each planet engage and disengage at different times, which might smooth
  the tooth loading, reducing wear and noise. This is the opposite of **rnf**.

* **rnf** (Tr has Np as a factor): `Tr % Np = 0`. Every planet engages the
  ring (and sun) with the same phase. Note since **rsm** means `(Tr+Ts)%Np=0`,
  this also means Np is a factor of Ts. This ensures the forces on the sun and
  ring gears are perfectly symetrical, which might reduce load and wear on the
  bearings. This is the opposite of **rnc**.

* **rnb** (ring has planets balanced): `min(Tr*(Np//2)%Np,-Tr*(Np//2)%Np)<=1
  and gcd(Tr,Np)<=2`. Only opposite planets engage the ring (and sun) with the
  same phase. This is a compromise between **rnc** and **rnf** that might give
  you the best of both worlds with reduced wear of teeth and bearings, less
  backlash, less noise, and less load oscilations. Note for Np=2 this is the
  same as **rnf**, for Np=3 it's the same as **rnc**, and for larger Np
  it's a looser constraint than **rnf** but tighter than **rnc**.

Note that **pgs** (`Tr=Ts+2*Tp`) means that if **rpc** (`iscoprime(Tr,Tp)`),
then `Tp` and `Ts` are also coprime, and `gcd(Tr,Ts)<=2`. So `Tr` and `Ts` are
either also coprime, or are both even and `Tr/2` and `Ts/2` are coprime.

Also **rsm** (`(Tr+Ts)%Np=0`) means that `Tr+Ts` must have `Np` as a factor,
and `Tr` and `Ts` either both have, or both don't have, `Np` as a factor. When
**rpc** (`iscoprime(Tr,Tp)`) we know that `gcd(Tr,Ts)<=2`, which means
`gcd(Tr+Ts,Tr,Ts)<=2`, which means `gcd(Np,Tr,Ts)<=2`. This means when `Tr`
and `Tp` are coprime, `Tr`, `Ts` and `Np` are either all coprime, or they are
all even and `Tr/2`, `Ts/2` and `Np/2` are all coprime. So `Np` can only be a
factor of `Tr` when `Tr` and `Tp` are coprime if `Np=2`.

This means the following;

1. **rpc** is equivalent to **psc**, because of **pgs**.

2. **rpc** is contradictory with **rnf** unless `Np=2`, because of **rsm** and
   **pgs**

3. **rpc** implies **rnc** when `Tr` and `Np` are not both even, because of
   **rsm** and **pgs**.

So **rpc** always gives us **psc**, and also **rnc** when `Np` or `Tr` is odd.
If we want **rnf** we can't also have **rpc** unless we have `Np=2`.


## Compound split-ring planetary gearbox

This has a second stage of planet gears on the same carrier and driven by the
same shaft of the first layer planet gears that engage with a second stage
ring with slightly different gearing. The first ring is fixed and the output
is the second ring. The small difference in gearing means a small rotation of
the secondary ring for every rotation of the carrier.  This gives us the
following attributes;

```python
Np              # number of planets.
Tr,Tp,Ts,m      # primary stage planetary gear attributes.
Tr2,Tp2,Ts2,m2  # secondary stage planetary gear attributes.
Dr,Dp,Ds        # primary stage pitch diameters.
Dr2,Dp2,Ds2     # secondary stage pitch diameters.
Pp = Tr%Np/Np   # primary stage ring-mesh phase difference between planets.
Pp2 = Tr2%Np/Np # secondary stage ring-mesh phase difference between planets.
```

We can think of the second stage in terms of change in size measured in teeth
added compared to the first stage;

```python
Tr2 = Tr + dr
Tp2 = Tp + dp
```

The second stage planets have the same axies as the first stage planets, and
they don't need to engage with a sun gear if they have a carrier to hold them
apart. Alternatively an idler sun gear can be used to hold them apart removing
the need for a carrier. This gives us a constraint that constrains the module
of the secondary ring stage;

```python
Dr - Dp = Dr2 - Dp2
m*(Tr - Tp) = m2*(Tr2 - Tp2)
m2 = m*(Tr - Tp)/(Tr2 - Tp2)
   = m*(Tr - Tp)/((Tr - Tp) + (dr-dp))
```

Note that even when teeth are added to the second stage gears, we normally add
more to the ring than the planet, which gives a reduction in the module, which
results in them having a slightly smaller diameter. This can be handy to give
extra clearance for a bearing around the second stage ring. If we add less
teeth to the ring than the planet they would instead be larger.

It may be possible to select secondry ring and planet gear sizes that result
in m2 being a standard module, but it is hard to do this while also selecting
a particular ratio. If we try to keep the same gear module, we must satisfy
the constraint dr = dp. So to keep the same module we must add as many
additional teeth to the planet as we do to the ring. This does not correspond
with the sizing for max gearing, and results in the ratio from the second
stage being around the same as another planetary stage.

```python
(Tr-Tp)+(dr-dp) = (Tr-Tp)*m/m2
dr-dp = (Tr-Tp)*(m/m2 - 1)
```

To get integer dr-dp value requires m/m2 be converted to an integer fraction,
and then (Tr-Tp) must be an integer multiple of that fraction's denominator.
For example m=0.5, m2=0.45, m/m2=10/9, Tr-Tp=36=4*9, (dr-dp)=4.

For the relative speeds of the gears we get;

```python
# ws = sun rotation rate
# wp = planet rotation rate
# wr = ring rotation rate
# wr2 = secondary ring rotation rate.
Ts*ws + Tp*wp - (Ts+Tp)*wc = 0           # (1) sun->planet
Tr*wr - Tp*wp - (Tr-Tp)*wc = 0           # (2) planet->ring
Tr2*wr2 - Tp2*wp - (Tr2 - Tp2)*wc = 0    # (3) planet2->ring2
Ts*ws + Tr*wr = (Ts + Tr)*wc             # (4) = (1) + (2)
```

These give us the following relationships between the different gear speeds;

```python
ws = (Ts+Tr)/Ts*wc - Tr/Ts*wr            # (5) from (4)
wr =(Ts+Tr)/Tr*wc - Ts/Tr*ws             # (6) from (4)
wc = Ts/(Ts+Tr)*ws + Tr/(Ts+Tr)*wr       # (7) from (4)
wp = -(Tr-Tp)/Tp*wc + Tr/Tp*wr           # (8) from (2)
wr2 = (Tr2 - (Tp2/Tp)*Tr)/Tr2*wc + (Tp2/Tp)*(Tr/Tr2)*wr # (9) as derived below.
```

The derevation of (9) is shown below;

```python
wr2 = (Tr2 - Tp2)/Tr2*wc + Tp2/Tr2*wp     # (10) from (3)
    = (Tr2 - Tp2)/Tr2*wc + Tp2/Tr2*(-(Tr-Tp)/Tp*wc + Tr/Tp*wr)   #  subst (8)
    = (Tr2 - Tp2)/Tr2*wc - Tp2/Tr2*((Tr-Tp)/Tp*wc - Tr/Tp*wr
    = (Tr2 - Tp2)/Tr2*wc - Tp2/Tr2*(Tr-Tp)/Tp*wc + Tp2/Tr2*Tr/Tp*wr
    = (Tr2 - Tp2)/Tr2*wc - (Tp2/Tp)*(Tr-Tp)/Tr2*wc + (Tp2/Tp)*(Tr/Tr2)*wr
    = (Tr2 - Tp2 - (Tp2/Tp)*(Tr-Tp))/Tr2*wc + (Tp2/Tp)*(Tr/Tr2)*wr
    = (Tr2 - Tp2 - (Tp2/Tp)*Tr + (Tp2/Tp)*Tp)/Tr2*wc + (Tp2/Tp)*(Tr/Tr2)*wr
    = (Tr2 - Tp2 - (Tp2/Tp)*Tr + Tp2)/Tr2*wc + (Tp2/Tp)*(Tr/Tr2)*wr
    = (Tr2 - (Tp2/Tp)*Tr)/Tr2*wc + (Tp2/Tp)*(Tr/Tr2)*wr
```

If we set wr=0 and substitute in wc we get the equation for wr2 from ws as;

```python
wr2 = (Tr2 - (Tp2/Tp)*Tr)/Tr2*wc              # from (9) with wr=0
    = (Tr2 - (Tp2/Tp)*Tr)/Tr2 * Ts/(Ts+Tr)*ws # (11) subst (7) with wr=0
```

This gives us a ws/wr2 ratio of;

```python
ws/wr2 = Tr2/(Tr2 - (Tp2/Tp)*Tr) * (Ts+Tr)/Ts
       = Tr2*Tp/(Tr2*Tp - Tp2*Tr) * (Ts+Tr)/Ts
```

Note that this is the ratio for the split-ring stage times the normal first
stage planetary gear ratio, which can be written as separate ratios for each
stage as;

```python
R1 = ws/wc = (Ts+Tr)/Ts
R2 = wc/wr2 = Tr2*Tp/(Tr2*Tp - Tp2*Tr)
            = Tr2*Tp/((Tr+dr)*Tp - (Tp+dp)*Tr)
            = Tr2*Tp/(Tr*Tp + dr*Tp - Tp*Tr -dp*Tr)
            = Tr2*Tp/(dr*Tp - dp*Tr)
N = (Tr2*Tp - Tp2*Tr) = (dr*Tp - dp*Tr) # put N = denominator of R2.
R2 = Tr2*Tp/N
```

Note the R2 ratio is similar to the ratio for harmonic drives with Tp2 = Tp
because they don't have planets and Tr2 = Tr-2, giving a ratio of -Tr/2. The
splitring approach can achieve significantly higher ratios because it is not
constrained to changing the ring gear by a even number so can do Tr/1 or
double the ratio, and by also changing the planet gear the ratio can be
greater than Tr/1. It also has the planetary first-stage to further multiply
the ratio by up to 10x. So it can achieve ratios more than 20x of harmonic
drives. The backlash is more than a harmonic drive, but the second stage is
not a full planetary stage and shares the same carrier, so it's a tiny bit
worse than a single-stage planetary, but better than a two stage planetary
while achiving ratios greater than even the highest three stage planetarys.

To maximize the ratio we need to maximize the second stage ratio R2, which is
achieved by making `N=(Tr2*Tp - Tp2*Tr)` as small as possible, but not zero.
Note if it actually is zero, the ratio becomes infinite and the secondary ring
gear will not rotate at all. For the max but not infinite gearing ratio we
would like the denominator for R2 to be 1 (the smallest non-zero result for
integer gear sizes). For a given Tr and Tp we can get the closest dp for
dr, or dr for dp, values to give the desired N value like this;

```python
dr*Tp - dp*Tr = N              # required for target N.
dr = round((Tr*dp + N)/Tp)     # gives closest dr from dp for target N.
dp = round((Tr*dr - N)/Tr)     # or dp from dr.
(Tp*dr - N) % Tr = 0    # requirement so that dp is integer for exact N.
(Tr*dp + N) % Tp = 0    # same requirement rearanged for dr is integer.
Tp*dr%Tr = N            # requirements re-arranged to find N from dr.
Tr*dp%Tp = N            # same thing rearranged to find N from dp.
```

Note `(Tr*dp + N)%Tp` looks like an
[LCG](https://en.wikipedia.org/wiki/Linear_congruential_generator) with a=Tr,
c=N, and m=Tp. This will produced psedo-random values from different dp
values, making it rather hard to find a dp value that gives the desired N value.
For `Tr*dp%Tp` the result will always be a multiple of the largest common
factor of Tp and Tr which is the minimum non-zero N value, and N=1 is only
possible when Tp and Tr are co-prime. If Tp and Tr are coprime we also know
that the mapping from dp to all possible 0<=N<Tp is complete for 0<=dp<Tp, so
this covers all N values 0<=N<Tp, and similarly 0<=dr<Tr will cover all N
values 0<=N<Tr. This constrains m/2 <= m2 <= m. Alternatively
`-Tp//2<dp<=Tp//2` and `-Tr//2<dr<=Tr//2` will also cover all 0<=N<Tp and
constrains m*2/3 <= m2 <= m*2.

Note it is also possible to have a negative N, which means the rotation
direction is reversed. The eqns are the same as above with N replaced by N%Tr
or N%Pr, using the same dr/pr ranges just chosen to produce the negative N
value.

Given that the ratio R2 of the second stage is effectively a random number
generator function of the dr and dp changes, and the requirement to satisfy
various other constraints on the relationships between gear sizes, this makes
choosing gear sizes to target a particular ratio while also satisfying
required and desired constraints very hard. Fortunately the typical gear sizes
are around 8 to 200 teeth, which makes an exhuastive search feasible.

Note that backlash is mostly in the planetary first stage and dominated by the
size of the sun gear (Assuming the sun gear is smaller than the planets). The
larger the sun gear, the less the backlash, but also means the less the gear
ratio in the first stage. However, the vast majority of the overall ratio
comes from the second stage, and the second stage ratio is less affected by
increasing the sun gear, so it might be worth having a larger sun gear to
reduce backlash if super-high ratios are not required.

The secondary planet gears are directly driven by the primary planet gears, so
we have a requirement that they have and maintain the right phase to engage
correctly with the secondary ring as they are driven around by the primary
planet gears. We use starting assembly position with the secondary ring also
meshing with the secondary planet0 with phase=0 on the right hand side. This
means the phase-difference between the primary and secondary planet0 is 0
where they mesh with the rings. If dr%Np!=0 then the primary-secondary phase
difference at their mesh points for the other planets will be different.
Additionally, if dp!=0 then the primary-secondary phase difference will be
different around the planets.

For the joined primary-secondary planets to be interchangable requires that
there is at least one angle where the phase=0 for both primary and secondary
for all planets so they match planet0. Since the phase offsets increase the
same for each planet, it is enough to prove that planet1 has a point were both
phase angles are 0. If this constraint is met, we can also calculate the
initial assembly rotation angle required for each identical planet-pair. The
constraint for planet-pairs to be interchangeable can be calculated as;

```python
(Tr/Np+k1)/Tp = (Tr2/Np + k2)/Tp2       # where k1 and k2 are integers.
(Tr/Np+k1)*Tp2 = (Tr2/Np + k2)*Tp
Tr*Tp2/Np - Tr2*Tp/Np = k2*Tp - k1*Tp2
Tr*Tp2 - Tr2*Tp = (k2*Tp - k1*Tp2)*Np
Tr*Tp2 - Tr2*Tp = k3*gcd(Tp,Tp2)*Np     # where k3 is a different integer.
Tr*Tp2 - Tr2*Tp = 0 (mod pf*Np)         # where pf=gcd(Tp,Tp2)
Tr*Tp2 = Tr2*Tp  (mod pf*Np)
# so we require
pf = gcd(Tp,Tp2)
(Tr*Tp2/pf)%Np == (Tr2*Tp/pf)%Np
```

The implications of this are;

1. In all cases, `Tp/pf%Np==Tp2/pf%Np==0` is not possible since if both had Np
   as a factor, it would be included in pf. So no values of Tp and Tp2 exist
   that would allow Tr and Tr2 to be anything.

2. For `Tr%Np==Tr2%Np==0`, AKA `pp=pp2=0`, it always works, since Tp and Tp2
   by definition have pf as a factor, so Tp and Tp2 can be anything. Planets
   all align the same and mesh with the rings with phase=0.

3. For `Tr%Np==Tr2%Np!=0` AKA `pp==pp2!=0`, requires `Tp/pf%Np = Tp2/pf%Np` to
   work. Note Tp=Tp2 is a special case of this. The planets all align and mesh
   with the rings with different phases, requiring different rotations.

4. For `Tr%Np!=Tr2%Np` AKA `pp!=pp2`, requires the full `(Tr*Tp2/pf)%Np ==
   (Tr2*Tp/pf)%Np` constraint with no simplifications.

Given the constraint that the planets are interchangable is met, the rotation
fraction of a full rotation for the initial assembly can be calculated;


```python
# fraction of a full rotation difference for each planet.
Pr = (Pp + k1)/Tp = (Pp2 + k2)/Tp2  # where k1,k2 are integers.

Pr = (Tr%Np+ k1*Np)/(Tp*Np) = (Tr2%Np + k2*Np)/(Tp2*Np)
Pr*(Tp*Np) = (Tr%Np+ k1*Np)
Pr*(Tp2*Np)= (Tr2%Np + k2*Np)
Pr*Tp2= Tr2%Np/Np + k2

Pr*Tp = Tr/Np     (mod 1)
Pr*Tp2 = Tr2/Np   (mod 1)
Pr = Tr/(Tp*Np)    (mod 1) ???
Pr = Tr2/(Tp2*Np)  (mod 1) ???

(Err... not finished here...)

```

### Split-Ring Variants

There are a few options on how these can be arranged;

1. Split-Ring with no sun gears, only split rings, and split planets in a
   carrier. This has primary ring as fixed, the carrier as the input , and
   secondary ring as the output. This doesn't give you the extra 4-10x ratio
   from a first-stage planetary gears, but removes the **rsm** constraint from
   the primary and secondary gears giving a wider range of spit-ring stage
   ratios. Note you could still add idler sun gears to provided outward
   pressure with this arrangement, but that adds the **rsm** constraints and
   you still need a carrier for the input which can provide that outward
   pressure for you. Without the first planetary stage this should give less
   backlash.

2. Planetary Split-Ring, with first stage sun gear, split planets in a
   carrier, and split rings. This has the primary ring as fixed, the first
   stage sun as input, and the secondary ring as output. This gives the extra
   4-10x ratio from the planetary first stage which might also improve
   efficiency by having less torque on a fast-moving first stage. This has the
   **rsm** constraint on the planetary first stage but not on the secondary
   stage, and relies on the carrier to provide outward pressure and hold the
   planets correctly aligned. Note you could also add a secondary idler gear
   to provide more outward pressure, but it's probably not necessary, and adds
   the **rsm** constraint to the second stage limiting options.

3. Idler Split-Ring, with a first stage sun gear, split planets, split rings,
   and a secondary idler sun gear. This is like Planetary Split-Ring with the
   same inputs and outputs, but because the idler provides outward pressure
   there is no need for a planet carrier, significantly simplifying it. This
   has the **rsm** constraint on both the primary and secondary stages. Note
   the torque difference between the primary and secondary rings translates to
   a twisting torque on the split-planets, which probably translates into them
   pressing and rubbing against the top and bottom of the casing that
   holds the planets in place. This friction cannot be reduced with any sort of
   bearing arrangement, only with smooth and lubricated surfaces. So the
   simplification of eliminating the carrier and bearings for the gears might
   be at the cost of efficiency.

## Onshape Design

### Onshape SpurGear.fs

There is a Spur Gear feature in Onshape. Actually, there are many gear
featurescripts;

* [Spur Gear - Custom feature](
https://cad.onshape.com/documents/5742c8cde4b06c68b362d748/w/b493e0cb681bbf9497d9f4b3/e/01a666571e625f8b819fd75b)
  * Only does spur gears, helica and herringbone
  * Official Onshape feature.
  * Fully public source.
* [GearLabFS](https://cad.onshape.com/documents/f349bdd78c53f3325055aefc/w/161d6a507877f1872b55c2b4/e/53214cbff7d86d5817cf8efb)
  ([forum
  discusion](https://forum.onshape.com/discussion/18686/gear-lab-cylindrical-bevel-face-gears))
    * has nice support for "inheriting" gear parameters and placement from the gear it
      meshes with.
    * Does nearly every type of gear: cylindrical, bevel, helical, inner,
      outer. Not worm gears?
    * Sadly bevel and possibly helical gear math is flawed, as explained on
      the forum.
    * Sadly much of the implementation is private.
* [Gear
Designer](https://cad.onshape.com/documents/db73276df7574c7e29b36a0a/v/75ffeaca38e6357b4b1f0b3e/e/8939b2d6675e0257aaa00fdf)
  * Does only bevel and spur gears, but correctly. Also does helical and herringbone but
    has a weird "helical shift" setting instead of helix angle.
  * Sadly implementation is private.

Sadly all of these have flaws that make them non-ideal for my application. The
absence of internal gear support can be kind-of worked around by using the
external gear and making a negative. Unfortunately this means the external
gear needs the tip-root fillets and addendum-dedendum distances inverted, and
it's not possible to do that with the official Spur Gear, and I think the
other Gears do this incorrectly for internal gears.

For this reason I've forked the offical Spur Gear and released it here;

https://cad.onshape.com/documents/398504e1cabca3abfcaa15e3/w/a5219c13997de77f0dedf950/e/362561dc150d4cef514ae2b9

This includes a heap of improvements and adds a Ring Gear configurable part
that can be just used.

### Onshape Split Ring Gear Design

The sample gearboxes were all designed on OnShape, with the design available at;

https://cad.onshape.com/documents/20f9c79862f9e146cf32354f/v/c195d1eac2888f9e323ba598/e/05de466a9d3c7a5d076da907?configuration=Enable_3D_Print_Bridges_%3Dfalse%3BGearDepth%3D0.004%2Bmeter%3BInput_Bolt_Diameter%3D0.002%2Bmeter%3BInput_Bolt_Pattern_Diameter%3D0.01%2Bmeter%3BInput_Bolt_Pattern_Number%3D4.0%3BList_3zy7YgDOqYAwHT%3DDefault%3BList_89ihjy7v5ZcINf%3DDefault%3BNum_Planets%3D3.0%3BOutput_Bolt_Diameter%3D0.002%2Bmeter%3BOutput_Bolt_Pattern_Diameter%3D0.01%2Bmeter%3BOutput_Bolt_Pattern_Number%3D4.0%3BPlanet1_Teeth%3D23.0%3BPlanet2_Teeth%3D21.0%3BRing1_Teeth%3D56.0%3BRing2_Teeth%3D52.0%3BStage1_Module%3D5.0E-4%2Bmeter%3BenableSun2Idler%3Dfalse&renderMode=0&uiState=682d5b06b675fa417cb7e972

Note that the planets, carrier, and first-stage ring include markers to
indicate their correct position for installation. These markers are pretty
small, and initial designs they were a bit too small for the slicer to render
well;

![Planet mark model](photos/PlanetMarkModel.jpg) ![Planet mark sliced](photos/PlanetMarkSlice.jpg)
![Ring mark model](photos/RingMarkModel.jpg) ![Rimg mark sliced](photos/RingMarkSlice.jpg)

## Gearboxes Made

![Gearboxes compared](photos/SR001-003_compare.jpg "Gearboxes 1 to 3 compared")

There are many more photos and vidio available at;

https://photos.app.goo.gl/Vqs8ipUKxrRDY4BYA

### Gearbox 1

![Gearbox1 printed](photos/SR001_plate.jpg "Gearbox 1 printed parts") ![Gearbox1 weight](photos/SR001_weight.jpg "Gearbox 1 weight")
![Gearbox1 height](photos/SR001_height.jpg "Gearbox 1 height") ![Gearbox1 width](photos/SR001_width.jpg "Gearbox 1 width")
![Gearbox1 demo](photos/SR001_demo.mp4 "Gearbox 1 demo")

First printed gearbox used;

* Num Planets: 3
* Stage1 Module: 0.5
* Ring1 teeth: 56
* Planet1 teeth: 23
* Sun1 teeth: 10
* Ring2 teeth: 52
* Planet2 teeth: 21
* Gear Depth: 4mm
* Enable Sun2 Idler: false
* Ratio: 394.7

This was the first choice for this search;

```bash
$ ./pgears.py -G=SRP --rpc --rp2c -m=0.5 -m2=0.5.. -s=10 -Dext=30 -R=400
```

I had -s=10 because that's the gear on the Oribiter's standard stepper-motor,
and -Dext=30 to try to make it fit within a 32mm diameter case. However,
including the case it was closer to 34mm diameter.

### Gearbox 2

![Gearbox2 printed](photos/SR002_plate.jpg) ![Gearbox2 weight](photos/SR002_weight.jpg)
![Gearbox2 height](photos/SR002_height.jpg) ![Gearbox2 width](photos/SR002_width.jpg)
![Gearbox2 demo](photos/SR002_demo.mp4)

The second printed gearbox used the same settings, but tweaked the design to
be a bit smaller.

### Gearbox 3

![Gearbox3 printed](photos/SR003_plate.jpg) ![Gearbox3 weight](photos/SR003_weight.jpg)
![Gearbox3 height](photos/SR003_height.jpg) ![Gearbox3 width](photos/SR003_width.jpg)
![Gearbox3 demo](photos/SR003_demo.mp4)

I wanted to try for something smaller but with an even higher ratio.

* Num Planets: 3
* Stage1 Module: 0.5
* Ring1 teeth: 34
* Planet1 teeth: 13
* Sun1 teeth = 8
* Ring2 teeth: 29
* Planet2 teeth: 11
* Sun2 teeth = 7
* Gear Depth: 3mm
* Enable Sun2 Idler: true
* Ratio: 659.75

Found as first choice with;

```bash
./pgears.py -G=SRI -spr=1.0 --rpc --rp2c -m2=0.5.. -tmin=4 -s=8.. -Dext=22 -R=600
```

I set `-spr=1.0 -tmin=4 -s=8..` to enable tiny sun2 idlers but have sun1 with at
least 8 teeth while requiring sun1 not be larger than planet1. Note this
solution has an external ring dedendum of only 18.25mm, so will fit
in a 21mm case. This means we could increase the gear module and still fit
within the target 24mm case.

## Gear Backlash

Backlash is the "slop" in the gear meshes, and is usually as the angle of play
at the output in arc-minutes (1/60deg). High precision gearboxes have around
0-3 arcminutes.

Backlash angle `jO` in a mesh between gears comes mostly from two different sources;

1. Gear tooth offsets: where the tooth face is shaved/worn down by `jn` mm
   (distance normal to tooth face).
2. Center distance offsets: where the gear centers are placed/pushed slightly
   `dc` too far apart.

These two sources can be translated into a transverse distance at the pitch
circle `jt`, which can be then translated into an angle `jO`;

```python
# jt contribution from jn tooth face offset.
jtn = jn*sqrt(1 - (sin(a)*cos(B))^2)/(cos(a)*cos(B))

# jt contribution from dc center offset.
jtc = 2*dc*tan()

# Total jt 
jt = jtn + jtc

# converted angular rotation in radians;
jO = jt/Rp
```

Note that backlash in early stages of a gearbox gets divided by the gear ratio
in the later stages to translate it into backlash at the output.


For planetary gears, center offset of a planet away from the ring means an
equal and opposite offset towards the planet. This means an increase in center
offset backlash between the ring and planet causes a decrease in offset
backlash between the planet and the sun. Similarly a center offset increase
between the sun and a planet causes a center offset decrease for the opposing
planets. Note that because everything is contained within the ring, any center
offset requires that there be some existing "free space" backlash from gear
tooth offsets or deliberatly applied center offsets. This means center-offset
backlash is significantly reduced (eliminated?) for planetary gears (unless
deliberatly applied).

Additionally, backlash of any type between the sun and multiple planets, and
the multiple planets and the ring, is constrained to the minimum of the
backlash for each individual planet. This tends to have a
statistical-reduction affect on the overal backlash, with planets with
bad/uneven backlash at a particular mesh point being "covered" by the other
planets.

Together these affects combine to significantly reduce backlash for planetary
gears compared to other gear arrangements.


## Gear Efficiency

https://khkgears.net/new/gear_knowledge/gear-nomenclature/gear-efficiency.html

The following study was really interesting, as it overturns lots of other
conventional wisdom about gear efficiency;

https://www.geartechnology.com/low-loss-gears

Among the conclusions are that small module, large pressure angle, large
face width, and increased helix all contribute to a more efficient gear.

I'd previously read that large pressure angles were less efficient due to the
forces being more transverse to the the direction of rotation, putting more
load on bearings etc. However, it turns out bearing losses are less then gear
friction losses. Also helical gears are meant to be less efficient than
straight spur gears, but it turns out transverse contact ratio hurts more. And
face width doesn't affect power losses at all.

Apparently high pressure angles reduce the coefficient of friction (due to
larger radius of curvature on the tooth face), and strengthen the tooth so you
can reduce the module and transverse contact ratio more. Helical angle does
increase losses, but it also gives you axial contact ratio, and increasing the
face width gives you even more, so you can reduce the transverse contact ratio
below 1.0 even, and that saves more than it costs.

Thinking about this it makes sense; high contact ratios means a long line of
action during which the teeth slide against each other meshing. A larger
module means wider and longer teeth, also giving a longer line of action,
and increasing the sliding distance in and out along the tooth. It is the
sliding in and out of "mesh" that has all the friction that burns energy, so
the "deeper the mesh", the more energy it burns.

The highest relative sliding velocities are at the ends of the line of action,
so even though helical gears increase the axial contact points and thus amount
of sliding, it means you can reduce the transverse contact ratio/length and
still having enough contact points for a strong mesh. So you can swap out
high-speed sliding transverse contact at the ends of the line of action for
more low-speed sliding axial contact in the middle of the line of action.

### Efficiency formulas



### Contact ratio

Transverse contact ratio is average number of teeth in contact over the path of action
line.

https://drivetrainhub.com/notebooks/gears/geometry/Chapter%203%20-%20Helical%20Gears.html#Contact
https://www.marplesgears.com/2019/02/contact-ratio-of-gears/

Et = Lt/Pb
Lt = sqrt(Ra1^2 - Rb1^2) + sqrt(Ra2^2 - Rb2^2) - (R1+R2)*sin(a)
Rb = Rp*cos(a)
Pb = 2*Rb*pi/z

Where

Et is the transverse contact ratio
Lt is the transverse line of action length.
Pb is the base pitch (distance between teeth at the base circle)
Ra1 is the addendum radius of gear 1
Rb1 is the base radius of gear1
Ra2 is the addendum radius of gear 2
Rb2 is the base radius of gear 2
R1 is the pitch circle radius of gear 1
R2 is the pitch circle radius of gear 2
B is helix angle
a is the transverse pressure angle of the tooth profile.
hw is working height (height of contacted portion of teeth).


