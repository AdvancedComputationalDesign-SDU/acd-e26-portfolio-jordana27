#! python 3
"""Generate Supports | Grasshopper Python 3

Inputs
  surface            — the reference roof (from Generate Surface).
  roots              — points on the ground where supports begin (list). If empty,
                       three roots are placed along the footprint's long axis.
  length             — length of a first-generation branch, model units (float).
  angle              — branching angle in degrees between parent and child (float).
  max_depth          — maximum recursion depth (int).
  seed               — random seed for branch rotation (int).
  attachment_targets — optional points where tips may attach (list). Wire in the
                       shared vertices from Generate Panels; without them, points
                       sampled on the surface are used.
  program_volumes    — optional closed Breps to keep clear (e.g. an entrance).
  attraction         — 0..1, how strongly children turn toward a free target (float, default 0.4).
  tolerance          — allowed endpoint gap for a verified contact, model units (float, default 0.01).
  pipe_radius        — optional trunk radius; pipes taper with depth (float, 0 = no pipes).
Outputs
  support_curves     — the kept 3D branch lines.
  contact_points     — tip points whose contact with the target was verified.
  branch_depths      — depth of each support curve (for colour or thickness).
  contact_gaps       — endpoint gap of each verified contact, model units.
  support_pipes      — optional pipe Breps around the support curves.

OOP: each Branch instance remembers its start, direction, length and depth.
Its grow() method decides whether the branch ATTACHES to the nearest free
target, SPLITS into children, or MISSES. Targets are claimed when a tip attaches,
so later branches steer toward the remaining gaps and contacts spread over the
roof. A branch whose subtree never attached is pruned.
"""
import math
import random

import rhinoscriptsyntax as rs
import Rhino.Geometry as rg

# ------------------------------------------------------------- defaults

DEFAULT_ATTRACTION = 0.4
DEFAULT_TOLERANCE = 0.01
CHILD_COUNT = 2          # children per split
LENGTH_DECAY = 0.75      # child length = parent length * LENGTH_DECAY
TRUNK_RATIO = 0.45       # trunk reaches this fraction of the roof height above its root
MIN_RISE = 0.25          # minimum Z component of a growth direction (keeps branches climbing)
CAPTURE_RATIO = 0.5    # a tip attaches if a free target is within CAPTURE_RATIO * its length
PIPE_TAPER = 0.7         # pipe radius multiplier per depth level
FALLBACK_SAMPLES = 8     # surface samples per direction when no targets are wired


# ------------------------------------------------------------ vector math

def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def scale(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    return math.sqrt(dot(a, a))


def unit(a):
    n = norm(a)
    return (0.0, 0.0, 1.0) if n < 1e-12 else scale(a, 1.0 / n)


def dist(a, b):
    return norm(sub(a, b))


def rotate(v, axis, radians):
    """Rodrigues rotation of v about a unit axis."""
    k = unit(axis)
    c, s = math.cos(radians), math.sin(radians)
    return add(add(scale(v, c), scale(cross(k, v), s)), scale(k, dot(k, v) * (1.0 - c)))


def perpendicular(v):
    """Any unit vector perpendicular to v."""
    helper = (1.0, 0.0, 0.0) if abs(v[0]) < 0.9 else (0.0, 1.0, 0.0)
    return unit(cross(v, helper))


def keep_rising(v):
    """Clamp a direction so it keeps climbing at least MIN_RISE."""
    v = unit(v)
    if v[2] >= MIN_RISE:
        return v
    horizontal = unit((v[0], v[1], 0.0)) if abs(v[0]) + abs(v[1]) > 1e-9 else (1.0, 0.0, 0.0)
    h = math.sqrt(1.0 - MIN_RISE ** 2)
    return (horizontal[0] * h, horizontal[1] * h, MIN_RISE)


# --------------------------------------------------------------- context

class GrowthContext:
    """Shared state for all branches: roof queries, targets, claims and settings."""

    def __init__(self, roof_z, targets, is_blocked, away_from, rng,
                 angle, max_depth, attraction):
        self.roof_z = roof_z            # function (x, y) -> roof Z or None outside
        self.targets = targets          # list of (x, y, z)
        self.claimed = set()            # indices of targets already used
        self.is_blocked = is_blocked    # function point -> bool (inside a program volume)
        self.away_from = away_from      # function point -> horizontal push vector
        self.rng = rng
        self.angle = math.radians(angle)
        self.max_depth = max_depth
        self.attraction = attraction

    def nearest_free_target(self, point, above_z):
        """Closest unclaimed target higher than above_z: (index, point) or (None, None)."""
        best, best_d = None, float("inf")
        for index, target in enumerate(self.targets):
            if index in self.claimed or target[2] <= above_z:
                continue
            d = dist(point, target)
            if d < best_d:
                best, best_d = index, d
        return (None, None) if best is None else (best, self.targets[best])


# ---------------------------------------------------------------- branch

class Branch:
    """One straight support segment that decides how it continues.

    State: start, direction, length, depth, plus the decision it made, the
    claimed target (if it attached) and its children.
    """

    def __init__(self, start, direction, length, depth, parent=None):
        self.start = start
        self.direction = unit(direction)
        self.length = length
        self.depth = depth
        self.parent = parent
        self.end = None
        self.status = "growing"     # becomes attached / split / missed
        self.target_index = None
        self.target = None
        self.decision = ""
        self.children = []

    # -- decisions -------------------------------------------------------

    def grow(self, ctx):
        """Place this branch, decide ATTACH / SPLIT / MISS, and recurse into children."""
        end = self._proposed_end(ctx)
        reach = CAPTURE_RATIO * self.length
        index, target = ctx.nearest_free_target(end, above_z=self.start[2])
        gap = dist(end, target) if target else float("inf")
        roof = ctx.roof_z(end[0], end[1])
        pierces = roof is not None and end[2] >= roof
        last = self.depth >= ctx.max_depth

        if target and gap <= reach:
            self._attach(ctx, index, target, f"free target {gap:.3f} away <= reach {reach:.3f}")
        elif target and (pierces or last) and gap <= 2.0 * reach:
            why = "tip would pierce the roof" if pierces else "max depth reached"
            self._attach(ctx, index, target, f"{why}; steered to target {gap:.3f} away")
        elif roof is None:
            self._miss(end, "left the roof footprint")
        elif pierces or last:
            why = "tip would pierce the roof" if pierces else "max depth reached"
            self._miss(end, f"{why}; no free target within {2.0 * reach:.3f}")
        else:
            self._split(ctx, end)
        return self

    def _proposed_end(self, ctx):
        """End point along the heading, pushed sideways out of any program volume."""
        direction = self.direction
        end = add(self.start, scale(direction, self.length))
        for _ in range(6):  # repulsion: bend the heading away until clear
            if not ctx.is_blocked(end):
                break
            direction = keep_rising(add(direction, ctx.away_from(end)))
            end = add(self.start, scale(direction, self.length))
        self.direction = direction
        return end

    def _attach(self, ctx, index, target, reason):
        ctx.claimed.add(index)
        self.end, self.target_index, self.target = target, index, target
        self.status = "attached"
        self.decision = f"ATTACH to target #{index}: {reason}"

    def _miss(self, end, reason):
        self.end = end
        self.status = "missed"
        self.decision = f"MISS: {reason}"

    def _split(self, ctx, end, child_length=None):
        if child_length is None:
            child_length = self.length * LENGTH_DECAY
        self.end = end
        self.status = "split"
        self.decision = f"SPLIT into {CHILD_COUNT}: no free target within reach {CAPTURE_RATIO * self.length:.3f}"
        phase = ctx.rng.uniform(0.0, 2.0 * math.pi)
        base_axis = perpendicular(self.direction)
        for k in range(CHILD_COUNT):
            axis = rotate(base_axis, self.direction, phase + 2.0 * math.pi * k / CHILD_COUNT)
            jitter = ctx.rng.uniform(0.85, 1.15)
            heading = rotate(self.direction, axis, ctx.angle * jitter)
            _, target = ctx.nearest_free_target(end, above_z=end[2])
            if target:  # attraction toward the nearest remaining gap in the roof
                pull = unit(sub(target, end))
                heading = add(scale(unit(heading), 1.0 - ctx.attraction), scale(pull, ctx.attraction))
            child = Branch(end, keep_rising(heading), child_length, self.depth + 1, self)
            self.children.append(child)
            child.grow(ctx)

    # -- queries -----------------------------------------------------------

    def leads_to_contact(self):
        """True if this branch or any descendant attached (used for pruning)."""
        return self.status == "attached" or any(c.leads_to_contact() for c in self.children)

    def kept(self):
        """This branch and its descendants that still lead to an attached tip."""
        if not self.leads_to_contact():
            return []
        out = [self]
        for child in self.children:
            out.extend(child.kept())
        return out

    def all(self):
        out = [self]
        for child in self.children:
            out.extend(child.all())
        return out

    def describe(self):
        s, d, e = self.start, self.direction, self.end
        return (
            f"Branch depth {self.depth}, length {self.length:.3f}\n"
            f"  start     ({s[0]:.3f}, {s[1]:.3f}, {s[2]:.3f})\n"
            f"  direction ({d[0]:.3f}, {d[1]:.3f}, {d[2]:.3f})\n"
            f"  end       ({e[0]:.3f}, {e[1]:.3f}, {e[2]:.3f})\n"
            f"  decision  {self.decision}"
        )


def grow_supports(root_points, ctx, length):
    """Grow one trunk per root and recurse. Returns the list of trunk Branches."""
    trunks = []
    for root in root_points:
        roof = ctx.roof_z(root[0], root[1])
        trunk_length = TRUNK_RATIO * (roof - root[2]) if roof is not None else length
        trunk = Branch(root, (0.0, 0.0, 1.0), max(trunk_length, 1e-3), 0)
        # The vertical trunk always splits; its children start at the given length.
        trunk.end = add(root, (0.0, 0.0, trunk.length))
        trunk._split(ctx, trunk.end, child_length=length)
        trunk.decision = f"SPLIT into {CHILD_COUNT}: trunk always splits at {TRUNK_RATIO:.0%} of roof height"
        trunks.append(trunk)
    return trunks


# ------------------------------------------------------ Rhino geometry glue

def make_roof_query(surface_id):
    """Return roof_z(x, y): Z where a vertical line meets the surface, or None."""
    srf = rs.coercesurface(surface_id)
    bbox = srf.GetBoundingBox(True)
    lo, hi = bbox.Min.Z - 1000.0, bbox.Max.Z + 1000.0
    tol = 1e-6

    def roof_z(x, y):
        line = rg.LineCurve(rg.Point3d(x, y, lo), rg.Point3d(x, y, hi))
        events = rg.Intersect.Intersection.CurveSurface(line, srf, tol, tol)
        if events is None or events.Count == 0:
            return None
        return max(ev.PointA.Z for ev in events)

    return roof_z


def make_volume_queries(volumes):
    """Return is_blocked(point) and away_from(point) for the program volumes."""
    breps = [rs.coercebrep(v) for v in as_list(volumes)]
    breps = [b for b in breps if b is not None and b.IsSolid]

    def is_blocked(p):
        pt = rg.Point3d(*p)
        return any(b.IsPointInside(pt, 1e-6, False) for b in breps)

    def away_from(p):
        pt = rg.Point3d(*p)
        for b in breps:
            if b.IsPointInside(pt, 1e-6, False):
                c = b.GetBoundingBox(True).Center
                return unit((p[0] - c.X, p[1] - c.Y, 0.0))
        return (0.0, 0.0, 0.0)

    return is_blocked, away_from


def fallback_targets(surface_id):
    """Interior surface samples used when no attachment targets are wired in."""
    u0, u1 = rs.SurfaceDomain(surface_id, 0)
    v0, v1 = rs.SurfaceDomain(surface_id, 1)
    n = FALLBACK_SAMPLES
    pts = []
    for i in range(1, n):
        for j in range(1, n):
            p = rs.EvaluateSurface(surface_id, u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * j / n)
            pts.append((p.X, p.Y, p.Z))
    return pts


def default_roots(surface_id):
    """Three ground points along the footprint's long axis."""
    bbox = rs.BoundingBox(surface_id)
    x0, y0 = bbox[0].X, bbox[0].Y
    x1, y1 = bbox[2].X, bbox[2].Y
    if (x1 - x0) >= (y1 - y0):
        return [(x0 + (x1 - x0) * f, 0.5 * (y0 + y1), 0.0) for f in (0.2, 0.5, 0.8)]
    return [(0.5 * (x0 + x1), y0 + (y1 - y0) * f, 0.0) for f in (0.2, 0.5, 0.8)]


def as_list(value):
    """Accept a list port, a single item (Item Access) or nothing."""
    if value is None:
        return []
    if isinstance(value, (str, bytes)) or not hasattr(value, "__iter__"):
        return [value]
    try:
        return [v for v in value if v is not None]
    except TypeError:
        return [value]


def to_xyz(p):
    p = rs.coerce3dpoint(p)
    return (p.X, p.Y, p.Z)


def verify_contact(branch, curve_id, surface_id):
    """Measure the curve end against its target and the roof; return (end, gap_target, gap_roof)."""
    end = rs.CurveEndPoint(curve_id)
    gap_target = end.DistanceTo(rg.Point3d(*branch.target))
    uv = rs.SurfaceClosestPoint(surface_id, end)
    gap_roof = end.DistanceTo(rs.EvaluateSurface(surface_id, uv[0], uv[1]))
    return end, gap_target, gap_roof


# -------------------------------------------------------------------- main

def run(surface_id, roots_in, length, angle, max_depth, seed, targets_in,
        volumes, attraction, tolerance, pipe_radius):
    roof_z = make_roof_query(surface_id)
    is_blocked, away_from = make_volume_queries(volumes)
    targets = [to_xyz(t) for t in as_list(targets_in)] or fallback_targets(surface_id)
    root_points = [to_xyz(r) for r in as_list(roots_in)] or default_roots(surface_id)

    ctx = GrowthContext(roof_z, targets, is_blocked, away_from, random.Random(seed),
                        angle, max_depth, attraction)
    trunks = grow_supports(root_points, ctx, length)

    every = [b for t in trunks for b in t.all()]
    kept = [b for t in trunks for b in t.kept()]

    curves, depths, contacts, gaps, pipes = [], [], [], [], []
    traced = None
    for branch in kept:
        if dist(branch.start, branch.end) < 1e-9:
            continue
        curve_id = rs.AddLine(branch.start, branch.end)
        curves.append(curve_id)
        depths.append(branch.depth)
        if pipe_radius:
            radius = pipe_radius * PIPE_TAPER ** branch.depth
            pipes.extend(rs.AddPipe(curve_id, [0.0], [radius], cap=1) or [])
        if branch.status == "attached":
            end, gap_target, gap_roof = verify_contact(branch, curve_id, surface_id)
            if gap_target <= tolerance and gap_roof <= tolerance:
                contacts.append(end)
                gaps.append(gap_target)
                if traced is None:
                    traced = (branch, gap_target, gap_roof)
            else:
                print(f"Unverified contact at target #{branch.target_index}: "
                      f"gap {gap_target:.5f}, roof gap {gap_roof:.5f}")

    counts = {s: sum(b.status == s for b in every) for s in ("attached", "split", "missed")}
    print(f"Roots: {len(root_points)} | targets: {len(targets)} | seed: {seed}")
    print(f"Branches grown: {len(every)} (attached {counts['attached']}, "
          f"split {counts['split']}, missed {counts['missed']})")
    print(f"Kept after pruning: {len(curves)} | pruned: {len(every) - len(kept)}")
    print(f"Verified contacts: {len(contacts)} (tolerance {tolerance})")
    if traced:
        branch, gap_target, gap_roof = traced
        print("\nTraced instance (first verified contact):")
        print(branch.describe())
        print(f"  check     endpoint-to-target gap {gap_target:.6f}, "
              f"endpoint-to-roof gap {gap_roof:.6f}, tolerance {tolerance}")
    return curves, contacts, depths, gaps, pipes


def port(name, default=None):
    """Read an input port; optional ports may be missing or unconnected."""
    value = globals().get(name)
    if value is None and default is not None:
        print(f"Note: '{name}' has no input, using default {default}")
    return default if value is None else value


surface = port("surface")
if surface is None:
    print("Connect the surface output of Generate Surface to 'surface'.")
else:
    support_curves, contact_points, branch_depths, contact_gaps, support_pipes = run(
        surface,
        port("roots"),
        float(port("length", 1.5)),
        float(port("angle", 30.0)),
        int(port("max_depth", 4)),
        int(port("seed", 0)),
        port("attachment_targets"),
        port("program_volumes"),
        float(port("attraction", DEFAULT_ATTRACTION)),
        float(port("tolerance", DEFAULT_TOLERANCE)),
        float(port("pipe_radius", 0.0)),
    )
