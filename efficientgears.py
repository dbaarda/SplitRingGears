#!/bin/python3
from math import *

# We define the following defaults for standard gears. We use a gear like this
# as the standard reference gear for other things like the friction coefficient.
m_std = 1.0
z_std = 20
a_std = 20
B_std = 0
ha_std = 1.0
hf_std = 1.25
hx_std = 1.0

# We set the base friction coefficient for a mesh between two standard default
# gears operating under these defined standard conditions (which are very
# close to T=0.1Kg.cm and N=1krpm for the reference gear). We use a fixed Ft
# and Fv rather than T and w because that is what u varies with, and it means
# torque scales up and speed scales down with the gear diameter, making the
# reference conditions closer to real working conditions for that gear size.
Ft_std = 1.0  # in N
Vt_std = 1000.0  # 1 m/s in mm/s

# This is the base friction coefficient for a mesh between two reference gears
# at the reference operating conditions. The following are typical friction
# coefficient values for different materials under similar conditions;
#
# * u=0.04: greased hardend steel+bronze.
# * u=0.06: greased standard CNC metal.
# * u=0.08: greased 8K tough resin/delrin.
# * u=0.12: lightly lubricated plastic prototype.
u_std = 0.1


# In https://www.geartechnology.com/low-loss-gears they say the coefficient of
# friction is variable with the following equation;
#
#   u = K * ((Ftb/b) / (Vsumc * Predc))^0.2
# Where
#   K is a constant that depends on the lubricant and gear surface.
#   Ftb = Ft/cos(a) is the transverse force at the base radius in N.
#   b is the gear width (axial contact length) in mm.
#   Vsumc = 2*Vt*sin(a) is pitch point sum sliding velocity in m/s.
#   Predc is the "reduced radius of curvature at the pitch point" in mm.
#
# The difference is how the lubricant gets distributed. Think of the axial
# contact line like a scraper being dragged across a surface covered with
# lubricant. Ftb is how hard it is pushed down, Vsumc is how fast it is
# dragged, b is how wide it is, and Predc is how sharp it is. A narrow sharp
# scraper dragged hard and slow will scrape the lubricant away. A wide
# round-edged scraper dragged fast and light will spread the lubricant evenly.
#
# We use the (more accurate) average axial contact length Cxavg instead of b,
# use (more correctly corresponding) transverse instead of normal reduced
# radius of curvature, and use our N and mm based units for everything. This
# means the helical terms cancel out, and we suck any units changes, constant
# terms, and minor differences into a `Ku` constant set from a baseline
# reference coefficent for a standard combination of gears and loading. This
# translates everything into;
#
#   u = Ku * ( (Ft/Vt) * (1/z1 +- 1/z2) / (m*Cxavg*cos(a)*sin(a)^2) )^0.2
#
# Where Ku is a constant that scales this eqn give u=u_ref for a mesh
# between g1=g2=g_std with the load Ft=Ft_std=1N and Vt=Vt_std=1m/s.
def u(g1=None, g2=None, Ft=Ft_std, Vt=Vt_std, u_ref=u_std):
  """Get the friction coefficient for a mesh.

  Args:
    g1,g2: the two meshing gears (default: g1=g_std, g2=g1).
    Ft: the transverse force at the pitch circle in N (default: Ft_std).
    Vt: the transverse velocity at the pitch circle in mm/s (default: Vt_std).
    u_ref: the reference friction coefficient of a default mesh and load.
  Returns:

 the adjusted friction coefficient for this mesh and load.
  """
  if g1 is None: g1 = g_std
  if g2 is None: g2 = g1
  # abs Ft and Vt to ignore direction and clamp Vt to avoid divide-by-zero.
  Ft = abs(Ft)
  Vt = max(abs(Vt), 1e-6)
  # Note we support either g1 or g2 being a ring.
  z1 = -g1.z if g1.is_ring else g1.z
  z2 = -g2.z if g2.is_ring else g2.z
  m, a, cx = g1.m, g1.a, g1.Cxavg(g2)
  Ku = u_ref / Ku_std
  u = Ku * ((Ft/Vt)*(1/z1 + 1/z2)/(m*cx*cosd(a)*sind(a)**2))**0.2
  # Clamp u between 0.3 and 2.5 times u_ref. This ensures reasonable values
  # around the Ft=0, Vt=0 singularitys. However, don't clamp for u_ref=1.0
  # which is used for setting Ku_std.
  return u if u_ref==1.0 else min(max(0.4*u_ref, u), 2.5*u_ref)


def u_adj(u_ref, Ft=Ft_std, Vt=Vt_std):
  """Adjust a u value for the standard Ft&Vt load for a different load."""
  # abs Ft and Vt ignore direction and clamp Vt to avoid divide-by-zero.
  Ft = abs(Ft)
  Vt = min(abs(Vt), 1e-6)
  u = u_ref * ((Ft*Vt_std)/(Vt*Ft_std))**0.2
  return min(max(0.4*u_ref, u), 2.5*u_ref)


def solve(f, x0=-1.0e9, x1=1.0e9, e=1.0e-9):
  """ Solve f(x)=0 for x where x0<=x<=x1 within +-e. """
  y0, y1 = f(x0), f(x1)
  # y0 and y1 must have different sign.
  assert y0*y1 <= 0
  while (x1 - x0) > e:
    xm = (x0 + x1) / 2.0
    ym = f(xm)
    if y0*ym > 0:
      x0,y0 = xm,ym
    else:
      x1,y1 = xm,ym
  return x0

def d2r(d):
  """Convert degrees to radians."""
  return d/180*pi

def r2d(r):
  """Convert radians to degrees."""
  return r/pi*180

def cosd(d):
  """cos() for degrees."""
  return cos(d2r(d))

def acosd(v):
  """acos() for degrees."""
  return r2d(acos(v))

def sind(d):
  """sin() for degrees."""
  return sin(d2r(d))

def asind(v):
  """asin() for degrees."""
  return r2d(asin(v))

def tand(d):
  """tan() for degrees."""
  return tan(d2r(d))

def atand(v):
  """atan() for degrees."""
  return r2d(atan(v))

def inv(a):
  """ The involute function. Note a is in radians, and this returns an angle in radians."""
  return tan(a) - a

def invd(d):
  """inv() for degrees."""
  return r2d(inv(d2r(d)))

def w2N(w):
  """Convert rad/sec into rpm."""
  return 60*w/(2*pi)

def N2w(N):
  """Convert rpm into rad/sec."""
  return N/60*2*pi

class Gear(object):
  """ A base class for a simple gear.

  All tooth geometry attributes use the transverse pressure angle and module,
  not the normal pressure angle and module. This decouples many gear
  dimensions from the helix angle, which simplifys many equations and means
  the gear diameters don't change when the helix angle is changed. All
  dimensions use the following units;

  * angles: degrees
  * lengths: mm
  * forces: N
  * torques: mN.m
  * velocities: mm/s
  * powers: mW
  * rotation speeds: rad/sec
  """
  z : int    # number of gear teeth.
  m : float  # transverse module in mm (pitch diameter per tooth).
  a : float  # transverse pressure angle in degrees.
  B : float  # helix angle in degrees.
  ha : float # addendum factor.
  hf : float # dedendum factor.
  hx : float # thickness factor.
  is_ring: bool # is this a ring gear?

  def __init__(self, z:int=z_std, m:float=m_std, a:float=a_std, B:float=B_std, ha:float=ha_std, hf:float=hf_std, hx:float=hx_std, is_ring:bool=False):
    self.z, self.m, self.a, self.B, self.ha, self.hf, self.hx, self.is_ring = z, m, a, B, ha, hf, hx, is_ring
    # We need to clamp ha for ring gears so Ra>Rb+0.1*m, otherwise they are invalid.
    if is_ring:
      self.ha = min(ha, z/2 * (1 - cosd(a)) - 0.1)

  def __repr__(self):
    fargs = ', '.join((f'{n}={getattr(self,n):.2f}' for n in ('m a B ha hf hx'.split())))
    return f'{self.__class__.__name__}(z={self.z}, {fargs}, isring={self.is_ring})'

  def __str__(self):
    rep = self.__repr__()
    props = f'sf={self.sf:.2f} sa={self.sa:.2f} La={self.La:.2f} Ea={self.Ea:.2f} Ex={self.Ex():.2f}'
    return f'{rep}: {props}'

  def assert_mesh(self, g2):
    assert self.m == g2.m
    assert self.a == g2.a
    assert self.B == g2.B
    assert self.ha < g2.hf
    assert self.hf > g2.ha
    assert not (self.is_ring and g2.is_ring)

  @property
  def b(self):
    """Get the tooth face width in mm (gear thickness)."""
    return self.m*self.hx

  @property
  def Dp(self):
    """Get the pitch diameter in mm from size and module."""
    return self.z*self.m

  @property
  def Db(self):
    """Get the base diameter in mm from the pitch diameter and pressure angle."""
    return self.Dp*cosd(self.a)

  @property
  def Da(self):
    """Get the tip diameter in mm from addendum factor ha."""
    return self.Dy(self.ha)

  @property
  def Df(self):
    """Get the root diameter in mm from dedendum factor hf."""
    return self.Dy(-self.hf)

  def Dy(self, hy):
    """Get the diameter in mm at an arbitary tooth height-factor hy.

    Note tooth height hy is distance scaled by m from the pitch-circle in the
    tooth direction. Use a negative hy for diameters inside the pitch circle
    for a normal gear, or outside the pitch cicled for a ring gear. For the
    tip diameter use hy=ha, for the root diameter use hy=-hf.
    """
    if self.is_ring: hy = -hy
    return (self.z + 2*hy) * self.m

  @property
  def Rp(self):
    """Get the pitch radius in mm from size and module."""
    return self.Dp/2

  @property
  def Rb(self):
    """Get the base radius in mm from the size, module, and pressure angle. """
    return self.Db/2

  @property
  def Ra(self):
    """Get the tip radius in mm from addendum factor ha."""
    return self.Da/2

  @property
  def Rf(self):
    """Get the root radius in mm from dedendum factor hf."""
    return self.Df/2

  def Ry(self, hy):
    """Get the radius in mm at an arbitary tooth hight-factor hy from the pitch circle."""
    return self.Dy(hy)/2

  @property
  def pp(self):
    """Get the pitch in mm at the pitch cicle."""
    return self.m*pi

  @property
  def pb(self):
    """ Get the pitch in mm at the base cicle."""
    return self.pp*cosd(self.a)

  @property
  def px(self):
    """ Get the axial pitch in mm from the helix angle."""
    try:
      return self.pp/tand(self.B)
    except:
      return inf

  @property
  def sp(self):
    """ Tooth thickness-factor at the pitch cicle."""
    return pi/2

  @property
  def sa(self):
    """ Tooth thickness-factor at the tip (addendum)."""
    return self.sy(self.ha)

  @property
  def sf(self):
    """ Tooth thickness-factor at the root (dedendum)."""
    return self.sy(-self.hf)

  def sy(self, hy):
    """Get the tooth thickness-factor at tooth height factor hy.

    Note this returns thickness scaled by m. For the tip thickness use hy=ha,
    for the root thickness use hy=-hf.
    """
    ay = self.ay(hy)
    sa = d2r(invd(self.a) - invd(ay)) # change in thickness from changed pressure angle
    # for ring gears, hy points inwards and teeth get thinner inwards.
    if self.is_ring: hy, sa = -hy, -sa
    dp, dy = self.z, self.z+2*hy  # diameters scaled by m.
    return dy*(self.sp/dp + sa)

  @property
  def mn(self):
    """Get the normal module from transverse module and helix angle."""
    return self.m*cosd(self.B)

  def ay(self, hy):
    """Get the pressure angle in degrees at an arbitary hy tooth height factor.

    Note this returns an angle in degrees like all the other angles.
    """
    try:
      return acosd(self.Rb/self.Ry(hy))
    except:
      # Ry(hy) is less than Rb.
      return 0

  @property
  def Bb(self):
    """Get the helix angle at the base radius."""
    return atand(cosd(self.a) * tand(self.B))

  def By(self, ry):
    """Get the helix angle at a radius ry from the pitch helix angle."""
    return atand(ry/self.Rp * tand(self.B))

  @property
  def La(self):
    """ Transverse addendum contact path length.

    This is the contact line length from the mid-pitch point to where the
    addendum disengages. It does not depend on the size of the other gear, and
    the summing La for both gears is the total transverse contact line length.
    """
    if self.is_ring:
      return self.Rp * sind(self.a) - sqrt(self.Ra**2 - self.Rb**2)
    else:
      return sqrt(self.Ra**2 - self.Rb**2) - self.Rp * sind(self.a)

  def Lt(self, g2=None):
    """ Transverse contact path length.

    Note if g2 is not provided, it assumes it is the same as this one.
    """
    if g2 is None: g2=self
    self.assert_mesh(g2)
    assert self.a == g2.a
    return self.La + g2.La

  @property
  def Ea(self):
    """Get the transverse addendum contact ratio.

    This is the contact ratio for the contact line length from the mid-pitch
    point to where the addendum disengages. It does not depend on the size of
    the other gear and summing Ea for meshing gears gives the total transverse
    contact ratio.
    """
    return self.La/self.pb

  def Et(self, g2=None):
    """Get the transverse contact ratio of a gear-pair.

    Note if g2 is not provided, it assumes it is the same as this one.
    """
    return self.Lt(g2)/self.pb

  def Ex(self, g2=None):
    """ Get axial contact ratio. """
    if g2 is None: g2=self
    return min(self.b, g2.b)/self.px

  def E(self, g2=None):
    """ Get total contact ratio. """
    return self.Et(g2) + self.Ex(g2)

  def Cxavg(self, g2=None):
   """Get the avg axial face contact line length."""
   return self.b*self.Et(g2)

  def Cxmin(self, g2=None, e=0.0001):
    """ Get the minimum axial face contact line length. """
    et=self.Et(g2)
    ex=self.Ex(g2)
    nt = (et-e) % 1
    nx = (ex-e) % 1
    cxavg = self.Cxavg(g2)
    if self.B == 0:
      return cxavg*(1 - nt/et) # == floor(et-e)*b
    elif nt+nx <= 1:
      return cxavg*(1 - nt*nx/(et*ex))
    else:
      return cxavg*(1 - (1-nt)*(1-nx)/(et*ex))

  def Chavg(self, g2=None):
    """Get the avg helical face contact line length."""
    return self.Cxavg(g2)/cosd(self.Bb)

  def Chmin(self, g2=None, e=0.0001):
    """Get the minimum helical face contact line length. """
    return self.Cxmin(g2,e)/cosd(self.Bb)

  def r(self, g2):
    """Get the gear ratio of a mesh with g2."""
    return - self.z / g2.z

  def w(self, Vt=Vt_std):
    """ Get speed w (rad/sec) from transverse velocity Vt (mm/sec)."""
    return Vt/self.Rp

  def T(self, Ft=Ft_std):
    """ Get torque T (mN.m) from transverse force at the pitch circle Ft (N)."""
    return Ft*self.Rp

  def Vt(self, w=None):
    """ The transverse velocity in mm/s at the pitch circle from rad/sec."""
    return Vt_std if w is None else w*self.Rp

  def Vb(self, w):
    """ The transverse velocity in mm/s at the base circle from rad/sec."""
    return self.Vt(w) * cosd(self.a)

  def Ft(self, T=None, Fr=0.0):
    """The transverse force in N at the pitch circle from T in mN.m and Fr in N."""
    # T and Fr are both directional, with the sign indicating fwd vs bwd.
    # Note Fr pushes forwards and backwards on each side of the tooth and
    # cancels out when calculating Ft. Use Ft(T) to calculate total force,
    # Ft(max(T,0.0),Fr) for isolated forward force, and Ft(min(T,0.0),-Fr) for
    # isolated backwards force.
    # Note T is in N.m and Rp is in mm.
    Ft = Ft_std if T is None else T/self.Rp
    return Ft + Fr/(2*tand(self.a))

  def Ftb(self, T=None, Fr=0.0):
    """The transverse force in N at the base circle from T in mN.m and Fr in N."""
    # Fr forward and backwards forces cancel so don't include Fr to get the
    # total force. However, you can use it to calculate the forward/backward
    # contributions in isolation.
    return self.Ft(T,Fr)/cosd(self.a)

  def Fr(self, T=None, Fr=0.0):
    """The total radial force in N from T in mN.m and Fr in N."""
    # For radial forces Fr doesn't cancel, but you can use Fr(T) to just get
    # the contribution from torque.
    return abs(self.Ft(T))*tand(self.a) + Fr

  def Fx(self, T=None, Fr=0.0):
    """The axial force in N from torque in mN.m and Fr in N."""
    # Fr forward and backwards forces cancel so don't include Fr to get the
    # total force. However, you can use it to calculate the forward/backward
    # contributions in isolation.
    return self.Ft(T, Fr)*tand(self.B)

  def Ftmax(self, g2=None, T=None, Fr=0.0):
    """The max tooth transverse force in N from torque in mN.m and Fr in N."""
    # This assumes the torque is shared equally between all contacting teeth.
    # Fr forward and backwards forces cancel so don't include Fr to get the
    # total tooth force. However, you can use it to calculate the front/back
    # tooth forces in isolation (e.g for wear).
    return self.Ft(T, Fr) / floor(self.E(g2))

  def u(self, g2=None, T=None, w=None, Fr=0.0, P=None, u_base=u_std):
    """The friction coefficient for a mesh and load."""
    # To take into account Fr, use u(g2,T,Fr,...) for the forward friction
    # coefficient, and u(g2,0.0,Fr,...) for the backwards friction
    # coefficient.
    if g2 is None: g2 = self
    self.assert_mesh(g2)
    T, w, Fr, P = self.L_in(T, w, Fr, P)
    return u(self, g2, self.Ft(T,Fr), self.Vt(w), u_base)

  def L_in(self, T=None, w=None, Fr=0.0, P=None):
    """Get input load T(mN.m), Fr(N), w(rad/s), P(mW) from partially provided values."""
    if w==None: w = P/T if T!=None and P!=None else self.w(Vt_std)
    if T==None: T = P/w if w!=None and P!=None else self.T(Ft_std)
    if P==None and T!=None and w!=None: P = T*w
    assert P == T*w
    return T, w, Fr, P

  def L_out(self, g2=None, T=None, w=None, Fr=0.0, P=None, u_ref=u_std):
    """Get the output load T,Fr,w,P transferred to g2 in a mesh."""
    if g2 is None: g2 = self
    T, w, Fr, P = self.L_in(T, w, Fr, P)
    Fta = self.Ft(max(T,0.0), Fr) # directional forward Ft
    Ftf = self.Ft(min(T,0.0), -Fr) # directional reverse Ft
    Vt = self.Vt(w) # directional rotation speed
    ua = u(self, g2, Fta, Vt, u_ref) # forward friction coefficient
    uf = u(self, g2, Ftf, Vt, u_ref) # reverse friction coefficient
    Ea1, Ea2 = self.Ea, g2.Ea
    z1 = -self.z if self.is_ring else self.z
    z2 = -g2.z if g2.is_ring else g2.z
    # Note this calculation of the "gear loss factor" is only accurate for
    # integer Ex values. For fractional Ex values the `(Ea1**2 + Ea2**2) /
    # (Ea1 + Ea2)` needs to be replaced with a complex numerical integration.
    assert isclose(self.Ex(g2), round(self.Ex(g2)), abs_tol=0.01)
    A = pi * (1/z1 + 1/z2)/cosd(self.B) * ((Ea1**2 + Ea2**2) / (Ea1 + Ea2))
    Ft_u = abs(Fta*ua - Ftf*uf)*A  # absolute friction force
    # directional friction opposes direction of rotation or force if not rotating.
    if w > 0 or (w==0 and T>0): Ft_u = -Ft_u
    Ft_sum = Fta + Ftf + Ft_u # directional total Ft.
    # Friction cannot exceed applied force if not moving.
    if w==0 and Ft_sum*T < 0: Ft_sum == 0.0
    T_out = g2.T(-Ft_sum) # directional torque applied to g2.
    Fr_out = g2.Fr(T_out, Fr) # Fr applied to g2.
    w_out = self.r(g2) * w # directional speed of g2.
    P_out = T_out * w_out # Power transfered to g2 (-ve means power sucked).
    return T_out, w_out, Fr_out, P_out

  def n(self, g2=None, T=None, w=None, Fr=0.0, P=None, u_ref=u_std):
    """The efficiency of a mesh."""
    # Note efficiency can be <0 or >1 when w and Fr are high and friction
    # forces exceed or contribute to the applied torque.
    P_in = self.L_in(T, w, Fr, P)[3]
    P_out = self.L_out(g2, T, w, Fr, P, u_ref)[3]
    return P_out/P_in if P_in else P_out*inf


# This is the reference gear used for defining things like the standard
# reference coefficient of friction u.
g_std=Gear()

# This is the reference coefficient of friction u value for u_ref=1.0. This is
# used when calculating u for different gears and loads to scale Ku so it
# gives the desired u_ref for the reference gears and load.
Ku_std = 1.0
print(f'{Ku_std=}, {u(u_ref=1.0)=}, {u_std=}')
Ku_std = u(u_ref=1.0)
print(f'{Ku_std=}, {u(u_ref=1.0)=}, {u_std=}')
print(f'{u()=}')

class Bearing(object):
  """ A gears bearing(s).

  Typical u values for different bearing types;

  * deep grove bearings: u = 0.0010 - 0.0015
  * cylindrical roller bearings: u = 0.0010 - 1.0018
  * angular contact ball bearings: 0.0015 - 0.0020
  * Taipered roller/spherical roller bearings: 0.0018 - 0.0040

  Typical f0 lubrication bearing type factors;

  * grease: f0=1.5 -> 2.0
  * oil-bath: 2.0 -> 4.0

  Typical lubricant kinematic viscosity in mm^2/s are;

  * Small bearing Low viscosity oils: 15 -> 30
  * Larger sealed bearing greases: 50 -> 100

  There can be 0 -> 2 rubber seals, with a value around 0.003 per seal for a
  d=20mm bearming.

  """
  d : float # the inner diameter in mm
  D : float # the outer diameter in mm
  B : float # the bearing height in mm
  Ns : int # number of rubber seals.
  u : float = 0.0015 # coefficient of friction.
  f0 : float = 1.5 # lubrication bearing type factor.
  v : float = 30 # lubricant kinematic viscosity in mm^2/s.
  Kr : float = 1.0 # The radial load factor.
  Kx : float = 2.0 # the axial load factor .
  Kw : float = 1e-10*f0*(v*60/(2*pi))**(2/3) # lubrication viscous drag factor.
  Ks : float = 0.003 / 20**2  # rubber seal drag factor.
  Fr_std : float = g_std.Fr() # default reference gear/load radial force Fr (N) value.
  Fx_std : float = g_std.Fx() # default reference gear/load axial force Fx (N) value.
  w_std : float = g_std.w()   # default reference gear/load w value.


  def __init__(self, d, D, B, Ns=0):
    self.d, self.D, self.B, self.Ns = d, D, B, Ns

  def __repr__(self):
    fargs = ', '.join((f'{n}={getattr(self,n):.2f}' for n in ('d D B Ns'.split())))
    return f'{self.__class__.__name__}({fargs})'

  def __str__(self):
    rep = self.__repr__()
    Tb, Tw, Ts, T, P = (v*1000.0 for v in (self.Tb(), self.Tw(), self.Ts(), self.T(), self.P()))
    props = f'{T=:.2f}mN.m = {Tb=:.2f} + {Tw=:.2f} + {Ts=:.2f}, {P=:.3f}mW'
    return f'{rep}: {props}'

  @property
  def Dm(self):
    """ The mean bearing diameter. """
    return (self.d + self.D)/2

  @property
  def Rm(self):
    """ The mean bearing radius."""
    return self.Dm/2

  def Fb(self, Fr=Fr_std, Fx=Fx_std):
    """ The effective bearing load force from radial and axial forces."""
    return self.Kr*Fr + self.Kx*Fx

  def Tb(self, Fr=Fr_std, Fx=Fx_std):
    """ The bearing load friction torque. """
    return self.u*self.Fb(Fr, Fx)*self.Rm

  def Tw(self, w=w_std):
    """ The viscous speed friction torque."""
    return self.Kw * w**(2/3) * self.Dm**3

  def Ts(self):
    """ The rubber seal drag torque."""
    return self.Ks * self.Ns * self.d**2

  def T(self, Fr=Fr_std, Fx=Fx_std, w=w_std):
    """ The total drag torque."""
    return self.Tb(Fr,Fx) + self.Tw(w) + self.Ts()

  def P(self, Fr=Fr_std, Fx=Fx_std, w=w_std):
    """ The total drag torque."""
    return self.T(Fr, Fx, w) * w


class Mesh(object):
  """ A base class for a simple mesh between two gears. """
  g1 : Gear  # The input gear.
  g2 : Gear  # The output gear.
  u_ref : float # The reference gear/load friction coefficient.

  def __init__(self, g1=None, g2=None, u_ref=u_std):
    if g1 is None: g1 = g_std
    if g2 is None: g2 = g1
    g1.assert_mesh(g2)
    self.g1, self.g2, self.u_ref = g1, g2, u_ref

  def __str__(self):
    g1, g2, r = self.g1, self.g2, self.r
    Lt = self.Lt
    Ex, Et, E = g1.Ex(g2), g1.Et(g2), g1.E(g2)
    Cxavg, Cxmin = g1.Cxavg(g2), g1.Cxmin(g2)
    n = self.n()
    return f'{r=:.1f} {Lt=:.2f}={g1.La:.2f}+{g2.La:.2f} {Et=:.2f}={g1.Ea:.2f}+{g2.Ea:.2f} {Ex=:.2f} {E=:.2f} {Cxavg=:.2f} {Cxmin=:.2f} {n=:.2%}'

  @property
  def r(self):
    r = self.g2.z/self.g1.z
    # ring gears spin in +r same direction.
    return r if self.g1.is_ring or self.g2.is_ring else -r

  @property
  def b(self):
    return min(self.g1.b, self.g2.b)

  @property
  def Lt(self):
    """ Transverse contact path length."""
    return self.g1.La + self.g2.La

  @property
  def Et(self):
    """Get the transverse contact ratio."""
    return self.Lt/self.g1.pb

  @property
  def Ex(self):
    """ Get axial contact ratio. """
    return self.b/self.g1.px

  @property
  def E(self):
    """ Get total contact ratio. """
    return self.Et + self.Ex

  @property
  def Cxavg(self):
   """Get the avg axial face contact line length."""
   return self.b*self.Et

  @property
  def Cxmin(self):
    """ Get the minimum axial face contact line length. """
    return self.g1.Cxmin(self.g2)

  @property
  def Chavg(self):
    """Get the avg helical face contact line length."""
    return self.Cxavg/cosd(self.g1.Bb)

  @property
  def Chmin(self):
    """Get the minimum helical face contact line length. """
    return self.Cxmin/cosd(self.g1.Bb)

  def n(self, T=None, w=None, Fr=0.0, P=None):
    return self.g1.n(self.g2, T, w, Fr, P, self.u_ref)

  def L_in(self, T=None, w=None, Fr=0.0, P=None):
    """Get input T,Fr,w,P from partially provided values."""
    return self.g1.L_in(self.g2, T, w, Fr, P)

  def L_out(self, T=None, w=None, Fr=0.0, P=None):
    return self.g1.L_out(self.g2, T, w, Fr, P)


def optB(ex, hx):
  """Get the required helix angle for the target axial contact ratio ex for a given gear widthfactor hx=b/m."""
  return atand(ex*pi/hx)

def opthx(ex, B=15):
  """ Get optimum width factor for the target axial contact ratio ex from helix angle B."""
  return ex*pi/tand(B)

def optha(z, et, a=a_std, is_ring=False):
  """Get optimum addendum factor (ha) values for a gear for a transverse contact ratio (et) for a given pressure angle (a).

  The optimum is with both gears having the same addendum transverse contact
  ratio and the total transverse contact ratio being at the target ha (e).
  """
  # For m=1 to simplify things.
  Ea = et/2
  Rp = z/2
  Rb = Rp*cosd(a)
  pb = pi*cosd(a)
  if is_ring:
    return Rp - sqrt((Rp*sind(a) - Ea*pb)**2 + Rb**2)
  else:
    return sqrt((Ea*pb + Rp*sind(a))**2 + Rb**2) - Rp


def opta(z, et, ha=1):
  """ Get optimum pressure angle (a) for the target transverse contact ratio (et) and addendum factor (ha)."""
  # This gets a bit hard...
  #
  # From the optha() eqn above we have;
  #
  # ha = sqrt((Ea*pp*cosd(a))**2 + Rp*(Ea*pp*sind(2*a) + Rp)) - Rp
  # ha = sqrt((Ea*pp*cosd(a))**2 + Rp*(Ea*pp*2*sind(a)*cosd(a) + Rp)) - Rp
  # (ha - Rp)^2 = (Ea*pp*cosd(a))**2 + Rp*(Ea*pp*2*sind(a)*cosd(a) + Rp)
  # (ha - Rp)^2 = (Ea*pp*cosd(a))**2 + 2*Rp*Ea*pp*sind(a)*cosd(a) + Rp^2
  # ha^2 - 2*ha*Rp = (Ea*pp*cosd(a))**2 + 2*Rp*Ea*pp*sind(a)*cosd(a)
  # ha*(ha - 2*Rp) = (Ea*pp*cosd(a))**2 + 2*Rp*Ea*pp*sind(a)*cosd(a)
  # ha*(ha - 2*Rp)/(Ea*pp) = (Ea*pp*cosd(a)^2 + 2*Rp*sind(a)*cosd(a)
  # ha*(ha - 2*Rp)/(Ea*pp) = cosd(a)*(Ea*pp*cosd(a) + 2*Rp*sind(a))
  # ha*(ha - Dp)/(Ea*pp) = cosd(a)*(Ea*pp*cosd(a) + Dp*sind(a))
  #
  # This eqn make all the symbolic solvers struggle, so just solve #
  # numerically, but note that for most z,et, only a narrow range of ha values
  # have a solution.
  return solve(lambda a: optha(z,et,a) - ha, 0.0, 45.0)


def optStats(z1, Et, Ex, m1=1, m2=None, a1=20, a2=None, B1=0, b1=4, b2=None, is_ring1=False, is_ring2=False):
  if b2 is None: b2=b1
  if m2 is None: m2=m1
  if a2 is None: a2=a1
  g1=Gear(z=z1, m=m1, a=a1, B=B1, hx=b1/m1, is_ring=is_ring1)
  print(g1)
  z2=round(z1*m1/m2)
  ha2=optha(z2, Et, a2, is_ring2)
  hf2=ha2+0.25
  hx2=b2/m2
  B2=optB(Ex, hx2)
  g2=Gear(z=z2, m=m2, a=a2, B=B2, ha=ha2, hf=hf2, hx=hx2, is_ring=is_ring2)
  print(g2)
  print('---')

def fmt_L(T, w, Fr, P):
  N=w2N(w)
  return f'{T=:.2f}mN.m {N=:.2f}rpm {Fr=:.2f}N {P=:.2f}mW'

def fmt_M(i, o, ni=1, no=1):
  n=(no*o[3])/(ni*i[3]) if i[3] else o[3]*inf
  return f'{ni}x({fmt_L(*i)}) -> {no}x({fmt_L(*o)}) {n=:.2%}'

def MeshStats(g1, g2, i=(), ng1=1, ng2=1):
  i = g1.L_in(*i)
  # we divide T and Fr across multiple output gears
  T, w, Fr = i[0]/ng2, i[1], i[2]/ng2
  u = g1.u(g2, T, w, Fr)
  o = g1.L_out(g2, T, w, Fr)
  # we multiply T and cancel Fr for multiple (balanced) input gears.
  T, w, Fr = o[0]*ng1, o[1], (0.0 if ng1>1 else o[2])
  o = g2.L_in(T, w, Fr)
  return f'{Mesh(g1, g2)!s}\n    {fmt_M(i, o, ng1, ng2)} {u=:.4f}'

print(f'Getting baseline stats for meshes of\n{g_std=}')
print(MeshStats(g_std, g_std))
print(MeshStats(g_std, g_std, i=(0,None,1.0)))
print(MeshStats(g_std, g_std, i=(None,0)))
print(MeshStats(g_std, g_std, i=(None,0,1.0)))
print()

def adjustm(g1, g2, m):
  """Get new z1,z2,m values when changing to a target m.

  Note this preserves the ratio and diameters exactly, which means the actual
  m value might be a little different from the target m value.
  """
  d = gcd(g1.z, g2.z)
  n = round(d*m/g1.m)
  z1, z2 = g1.z*n//d, g2.z*n//d
  m = g1.Dp/z1
  return z1, z2, m


def optGears(g1, g2, Et=0.5, Ex=1.0, m=None, a=None, b=None, hx=None):
  """Optimize a gear pair."""
  c = g1.Rp + g2.Rp
  if m is None:
    z1,z2,m = g1.z, g2.z, g1.m
  else:
    z1,z2,m = adjustm(g1,g2,m)
  if a is None: a = g1.a
  if b is None: b = g1.b
  if hx is None: hx = b/m
  B = optB(Ex,hx)
  ha1,ha2 = optha(z1, Et, a, g1.is_ring), optha(z2,Et,a, g2.is_ring)
  hf1,hf2 = ha2+0.25, ha1+0.25
  return Gear(z1, m, a, B, ha1, hf1, hx, is_ring=g1.is_ring), Gear(z2, m, a, B, ha2, hf2, hx, is_ring=g2.is_ring)

def optPGears(r, p, s, Et=1.0, Ex=1.0, m=None, a=None, b=None, hx=None):
  """Optimize a planetary Ring/Planet/Sun trio."""
  assert (r.a == p.a == s.a)
  assert (r.z == s.z + 2*p.z)
  if m is None: m = r.m
  if a is None: a = s.a
  if b is None: b = s.b
  if hx is None: hx = b/m
  B = optB(Ex,hx)
  r_ha, p_ha, s_ha = optha(r.z, Et, a, r.is_ring), optha(p.z, Et, a, p.is_ring), optha(s.z, Et, a, s.is_ring)
  r_hf, p_hf, s_hf = p_ha+0.25, s_ha+0.25, p_ha+0.25
  return Gear(r.z, m, a, B, r_ha, r_hf, hx, is_ring=True), Gear(p.z, m, a, B, p_ha, p_hf, hx), Gear(s.z, m, a, B, s_ha, s_hf, hx)

def OptPGearsOut(n,r,p,s, Et=1.0, Ex=1.0, m=None, a=None, b=None, hx=None, i=()):
  print(f'Optimizing SRP r{n} p{n} s{n} mesh with {Et=} {Ex=}:')
  ro,po,so = optPGears(r, p, s, Et, Ex, m, a, b, hx)
  print(f'  r{n} -> r{n}o={ro!s}')
  print(f'  p{n} -> p{n}o={po!s}')
  print(f'  s{n} -> s{n}o={so!s}')
  si = s.L_in(*i)
  spi = s.L_in(si[0]/3, si[1])
  pri = s.L_out(p,*spi)
  print(f'  s{n}  + p{n}  = {MeshStats(s,p,si, ng1=1, ng2=3)}')
  print(f'  s{n}o + p{n}o = {MeshStats(so,po, si, ng1=1, ng2=3)}')
  print(f'  p{n}  + r{n}  = {MeshStats(p,r,pri,ng1=3, ng2=1)}')
  print(f'  p{n}o + r{n}o = {MeshStats(po,ro,pri,ng1=3, ng2=1)}')
  return ro,po,so

def OptOut(n1,n2,g1,g2):
  print(f'Optimizing {n1} + {n2} mesh:')
  g1o,g2o = optGears(g1, g2, Et, Ex, m, a, b)
  print(f'  {n1} -> {n1}o={g1o!s}')
  print(f'  {n2} -> {n2}o={g2o!s}')
  print(f'  {n1}  + {n2}  = {MeshStats(g1,g2)}')
  print(f'  {n1}o + {n2}o = {MeshStats(g1o,g2o)}')

b = 4.0
m1 = 0.5
m2 = m1*(34 - 13)/(29 - 11)
hx1,hx2 = b/m1,b/m2
s1 = Gear( 8, m=m1, hx=hx1)
p1 = Gear(13, m=m1, hx=hx1)
r1 = Gear(34, m=m1, hx=hx1, is_ring=True)
s2 = Gear( 7, m=m2, hx=hx2)
p2 = Gear(11, m=m2, hx=hx2)
r2 = Gear(29, m=m2, hx=hx2, is_ring=True)

print('Optimizing the following gears.')
print(f'{r1=!s}')
print(f'{p1=!s}')
print(f'{s1=!s}')
ro6,_,_ = OptPGearsOut('1',r1,p1,s1, a=40, Et=0.5)
#ro8,_,_ = OptPGearsOut('1',r1,p1,s1, a=40, Et=0.6)
ro1,_,_ = OptPGearsOut('1',r1,p1,s1, a=40, Et=1.0)

print('Optimizing the following gears.')
print(f'{r2=!s}')
print(f'{p2=!s}')
print(f'{s2=!s}')
OptPGearsOut('2',r2,p2,s2, a=40, Et=0.5)
#OptPGearsOut('2',r2,p2,s2, a=40, Et=0.6)
OptPGearsOut('2',r2,p2,s2, a=40, Et=1.0)

b1 = Bearing(1,3,1)
b2 = Bearing(20,27,4,2)

print(f'{b1=}')
print(f'b1=' + str(b1))
print(f'{b2=}')
print(f'b2=' + str(b2))
