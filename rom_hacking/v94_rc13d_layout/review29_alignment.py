#!/usr/bin/env python3
"""P15D: offline layout contracts; no writes to ISO, no renderer hooks."""
from dataclasses import dataclass
from review28_headers import centered_header

SHOP_IDS = (869, 870, 871, 872, 873, 874, 875, 896, 897, 929)
DYNAMIC_SHOP_IDS = (873, 874)
OPTION_IDS = (119, *range(479, 503))
RECORD_IDS = (*range(997, 1013), 1015)

@dataclass(frozen=True)
class Measure:
    advance: int
    ink_left: int
    ink_right: int

    def __post_init__(self):
        if (any(type(v) is not int for v in (self.advance,self.ink_left,self.ink_right))
                or self.advance <= 0 or self.ink_left >= self.ink_right):
            raise ValueError("invalid renderer measurement")

    @property
    def lo(self): return min(0,self.ink_left)

    @property
    def hi(self): return max(self.advance,self.ink_right)

    @property
    def width(self): return self.hi-self.lo

@dataclass(frozen=True)
class Row:
    label: Measure
    # Each slot contains every alternative that can occupy it.
    # Multiple simultaneously visible choices have separate slots.
    slots: tuple[tuple[Measure,...],...]
    y: int

@dataclass(frozen=True)
class Layout:
    label_ink_x: int
    value_ink_rights: tuple[int,...]
    label_origins: tuple[int,...]
    value_origins: tuple[tuple[tuple[int,...],...],...]
    ys: tuple[int,...]

def shop_header(*,role,measurement,y,height,text_y):
    # Classify at the verified native call site, not by string or ID alone.
    # IDs above seed discovery; other shop constructors must be audited too.
    if role != "verified_shop_title":
        raise ValueError("unverified consumer")
    return centered_header(advance=measurement.advance,
        ink_left=measurement.ink_left,ink_right=measurement.ink_right,
        y=y,height=height,text_y=text_y)

def align_rows(rows,*,left,right,gap=8,slot_gap=8):
    """All rows/pages supplied together; keep y and choice order unchanged.
    Inputs are real renderer metrics when used for native integration.
    Returns draw origins for every alternative, not state or input changes.
    """
    if not (rows and 0<=left<right<=480 and gap>=0 and slot_gap>=0):
        raise ValueError("invalid panel")
    if any(not r.slots or any(not s for s in r.slots) or
           not 0<=r.y<272 for r in rows):
        raise ValueError("invalid row")
    n=max(len(r.slots) for r in rows)
    # Rightmost slots share an edge even if different rows have fewer slots.
    slot_groups=[[] for _ in range(n)]
    for r in rows:
        for i,s in enumerate(r.slots,n-len(r.slots)):
            slot_groups[i].extend(s)
    edges=[0]*n
    boundary=right
    for i in reversed(range(n)):
        m=slot_groups[i]
        tail=max(v.hi-v.ink_right for v in m)
        edges[i]=boundary-tail
        boundary=edges[i]-max(v.ink_right-v.lo for v in m)-slot_gap
    values_left=boundary+slot_gap
    label_edge=left+max(r.label.ink_left-r.label.lo for r in rows)
    labels=tuple(label_edge-r.label.ink_left for r in rows)
    if any(x+r.label.hi+gap>values_left for x,r in zip(labels,rows)):
        raise ValueError("columns overlap; widen panel or review native consumer")
    origins=tuple(tuple(tuple(edges[i]-v.ink_right for v in s)
                         for i,s in enumerate(r.slots,n-len(r.slots))) for r in rows)
    return Layout(label_edge,tuple(edges),labels,origins,tuple(r.y for r in rows))

def verify_control(*,left,right,label_origin,label,control_x,control_width,gap=8):
    """Check opaque audio controls without modifying their native geometry."""
    if not (0<=left<right<=480 and gap>=0 and control_width>0 and
            left<=label_origin+label.lo and
            label_origin+label.hi+gap<=control_x and
            control_x+control_width<=right):
        raise ValueError("control overlaps or leaves panel")
    return control_x,control_width
