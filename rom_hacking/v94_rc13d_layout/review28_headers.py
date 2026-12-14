#!/usr/bin/env python3
"""P15C: single-line centered headers, offline geometry only."""
from dataclasses import dataclass

VIEW_W=480
VIEW_H=272
MARGIN=8
PADDING=8
SHOP_HEADER_ID=871
SHOP_HEADER="Compañía Rosen Queen, sucursal de la aldea de Holt"

@dataclass(frozen=True)
class Header:
    x:int
    y:int
    width:int
    height:int
    text_x:int
    text_y:int

def centered_header(*,advance:int, ink_left:int, ink_right:int,
                    y:int, height:int, text_y:int,
                    left:int=MARGIN, right:int=VIEW_W-MARGIN,
                    padding:int=PADDING)->Header:
    """Ink bounds are exclusive on the right, relative to the draw origin.
    Preserve existing native y/height/text_y. Never wrap or scale.
    All input measurements must come from the correct renderer.
    """
    vals=(advance,ink_left,ink_right,y,height,text_y,left,right,padding)
    if any(type(v) is not int for v in vals):
        raise ValueError("integer native coordinates required")
    if not (0<=left<right<=VIEW_W and padding>=0 and
            advance>0 and ink_left<ink_right and
            0<=y<y+height<=VIEW_H and y<=text_y<y+height):
        raise ValueError("invalid native geometry")
    # Center the visible ink, including the real glyph bearings.
    center2=left+right
    text_x=(center2-ink_left-ink_right)//2
    visible_left=text_x+ink_left
    visible_right=text_x+ink_right
    # Reserve both ink and advance, with equal margins about the center.
    required_left=min(text_x,visible_left)-padding
    required_right=max(text_x+advance,visible_right)+padding
    width=max(center2-2*required_left,2*required_right-center2)
    x=(center2-width)//2
    if x<left or x+width>right:
        raise ValueError("single-line header does not fit: manual review")
    return Header(x,y,width,height,text_x,text_y)
