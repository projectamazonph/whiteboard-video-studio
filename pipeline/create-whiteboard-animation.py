#!/usr/bin/env python3
"""
Whiteboard Animation Renderer
Renders scenes as whiteboard-style animations with progressive drawing,
animated hand cursor, and brand styling. Uses MoviePy + Pillow + OpenCV.
All free, no paid APIs.
"""

import argparse, json, os, sys, math, random, uuid
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

try:
    from moviepy import VideoClip, AudioClip, AudioFileClip, concatenate_videoclips
    from moviepy import vfx as moviepy_vfx
    HAS_MOVIEPY = True
except ImportError:
    HAS_MOVIEPY = False

try:
    import cv2
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False

# ── Brand Colors ──────────────────────────────────────────────────────────────
BRAND = {
    "canvas":       (255, 253, 245),  # Warm white
    "primary":      (26, 26, 46),     # Deep Navy
    "accent":       (255, 107, 53),   # Orange
    "success":      (40, 167, 69),    # Green
    "error":        (220, 53, 69),    # Red
    "gold":         (255, 215, 0),    # Gold
    "draw_ink":     (44, 44, 62),     # Ink color
    "hand_fill":    (255, 213, 184),  # Hand skin tone
    "shadow":       (200, 198, 190),  # Light shadow
    "text_body":    (60, 60, 72),     # Body text
    "subtitle":     (100, 100, 110),  # Subtitle text
}

RESOLUTIONS = {
    "1080p": (1920, 1080),
    "720p":  (1280, 720),
    "draft": (854, 480),
}

# ── FONT HANDLING ──────────────────────────────────────────────────────────

def _find_font(size=36, bold=False):
    """Try to find a good sans-serif font available on the system."""
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ]
    # Also check common locations
    import glob
    for pattern in ["/usr/share/fonts/**/*.ttf", "/usr/local/share/fonts/**/*.ttf"]:
        for f in glob.glob(pattern, recursive=True):
            candidates.append(f)
    
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


# ── SVG ICON RENDERER ────────────────────────────────────────────────────────

def generate_svg_icon(description, size=(120, 120), color=(44, 44, 62)):
    """
    Generate a simple SVG icon based on text description.
    Uses geometric primitives to create recognizable icons.
    Returns SVG as XML string, then we rasterize it.
    """
    # Icon templates mapped to keywords
    icons = {
        "magnifying_glass": _svg_magnifying_glass(size, color),
        "target": _svg_target(size, color),
        "lightbulb": _svg_lightbulb(size, color),
        "chart_up": _svg_chart_up(size, color),
        "star": _svg_star(size, color),
        "check": _svg_check(size, color),
        "cross": _svg_cross(size, color),
        "arrow_right": _svg_arrow_right(size, color),
        "arrow_up": _svg_arrow_up(size, color),
        "dollar": _svg_dollar(size, color),
        "people": _svg_people(size, color),
        "computer": _svg_computer(size, color),
        "book": _svg_book(size, color),
        "gear": _svg_gear(size, color),
        "trophy": _svg_trophy(size, color),
        "shield": _svg_shield(size, color),
        "hand": _svg_hand_pointer(size, color),
    }
    
    desc_lower = description.lower()
    for key, svg_func in icons.items():
        if key.replace("_", " ") in desc_lower:
            return svg_func
    
    # Check word by word
    words = desc_lower.split()
    for word in words:
        for key in icons:
            if key.replace("_", " ") == word or key == word:
                return icons[key]
    
    # Default: return a simple circle icon
    return _svg_default_icon(size, color)


def _svg_dim(size):
    w, h = size if isinstance(size, tuple) else (size, size)
    if isinstance(size, int):
        w = h = size
    return w, h

def _svg_base(size, color):
    r, g, b = color
    return f'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size[0]} {size[1]}" fill="rgb({r},{g},{b})"'

def _svg_magnifying_glass(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <circle cx="{w*0.4}" cy="{h*0.4}" r="{min(w,h)*0.3}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(3, w//30)}"/>
      <line x1="{w*0.6}" y1="{h*0.6}" x2="{w*0.85}" y2="{h*0.85}" stroke="rgb({r},{g},{b})" stroke-width="{max(4, w//20)}" stroke-linecap="round"/>
    </svg>'''

def _svg_target(size, color):
    w, h = size
    r, g, b = color
    cx, cy = w/2, h/2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <circle cx="{cx}" cy="{cy}" r="{min(w,h)*0.35}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//40)}"/>
      <circle cx="{cx}" cy="{cy}" r="{min(w,h)*0.2}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//40)}"/>
      <circle cx="{cx}" cy="{cy}" r="{min(w,h)*0.08}" fill="rgb({r},{g},{b})"/>
      <line x1="{cx-min(w,h)*0.35}" y1="{cy}" x2="{cx+min(w,h)*0.35}" y2="{cy}" stroke="rgb({r},{g},{b})" stroke-width="1" opacity="0.3"/>
      <line x1="{cx}" y1="{cy-min(w,h)*0.35}" x2="{cx}" y2="{cy+min(w,h)*0.35}" stroke="rgb({r},{g},{b})" stroke-width="1" opacity="0.3"/>
    </svg>'''

def _svg_lightbulb(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <path d="M{w*0.5} {h*0.05} C{w*0.25} {h*0.05} {w*0.2} {h*0.35} {w*0.25} {h*0.45} C{w*0.3} {h*0.55} {w*0.35} {h*0.55} {w*0.35} {h*0.65} L{w*0.35} {h*0.75} L{w*0.65} {h*0.75} L{w*0.65} {h*0.65} C{w*0.65} {h*0.55} {w*0.7} {h*0.55} {w*0.75} {h*0.45} C{w*0.8} {h*0.35} {w*0.75} {h*0.05} {w*0.5} {h*0.05}Z" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linejoin="round"/>
      <line x1="{w*0.35}" y1="{h*0.82}" x2="{w*0.65}" y2="{h*0.82}" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linecap="round"/>
      <line x1="{w*0.38}" y1="{h*0.9}" x2="{w*0.62}" y2="{h*0.9}" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linecap="round"/>
      <line x1="{w*0.42}" y1="{h*0.96}" x2="{w*0.58}" y2="{h*0.96}" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linecap="round"/>
    </svg>'''

def _svg_chart_up(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <rect x="{w*0.1}" y="{h*0.8}" width="{w*0.8}" height="{h*0.15}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//40)}"/>
      <polyline points="{w*0.2},{h*0.75} {w*0.35},{h*0.55} {w*0.5},{h*0.6} {w*0.65},{h*0.35} {w*0.8},{h*0.2}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(3, w//30)}" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="{w*0.8}" cy="{h*0.2}" r="{max(3, w//25)}" fill="rgb({r},{g},{b})"/>
    </svg>'''

def _svg_star(size, color):
    w, h = size
    r, g, b = color
    cx, cy = w/2, h/2
    points = []
    for i in range(5):
        angle = math.radians(-90 + i * 72)
        points.append(f"{cx + math.cos(angle)*w*0.4},{cy + math.sin(angle)*h*0.4}")
        angle2 = math.radians(-90 + i * 72 + 36)
        points.append(f"{cx + math.cos(angle2)*w*0.15},{cy + math.sin(angle2)*h*0.15}")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <polygon points="{" ".join(points)}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linejoin="round"/>
    </svg>'''

def _svg_check(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <path d="M{w*0.15} {h*0.5} L{w*0.4} {h*0.75} L{w*0.85} {h*0.2}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(4, w//22)}" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>'''

def _svg_cross(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <line x1="{w*0.2}" y1="{h*0.2}" x2="{w*0.8}" y2="{h*0.8}" stroke="rgb({r},{g},{b})" stroke-width="{max(4, w//22)}" stroke-linecap="round"/>
      <line x1="{w*0.8}" y1="{h*0.2}" x2="{w*0.2}" y2="{h*0.8}" stroke="rgb({r},{g},{b})" stroke-width="{max(4, w//22)}" stroke-linecap="round"/>
    </svg>'''

def _svg_arrow_right(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <line x1="{w*0.1}" y1="{h*0.5}" x2="{w*0.85}" y2="{h*0.5}" stroke="rgb({r},{g},{b})" stroke-width="{max(4, w//20)}" stroke-linecap="round"/>
      <polyline points="{w*0.65},{h*0.25} {w*0.9},{h*0.5} {w*0.65},{h*0.75}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(4, w//20)}" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>'''

def _svg_dollar(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <circle cx="{w*0.5}" cy="{h*0.5}" r="{min(w,h)*0.35}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <text x="{w*0.5}" y="{h*0.6}" text-anchor="middle" font-size="{h*0.5}" fill="rgb({r},{g},{b})" font-family="sans-serif" font-weight="bold">$</text>
    </svg>'''

def _svg_computer(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <rect x="{w*0.15}" y="{h*0.08}" width="{w*0.7}" height="{h*0.55}" rx="{min(w,h)*0.04}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <rect x="{w*0.22}" y="{h*0.15}" width="{w*0.56}" height="{h*0.35}" rx="2" fill="rgb({r},{g},{b})" opacity="0.1"/>
      <line x1="{w*0.35}" y1="{h*0.65}" x2="{w*0.65}" y2="{h*0.65}" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <line x1="{w*0.5}" y1="{h*0.65}" x2="{w*0.5}" y2="{h*0.78}" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <line x1="{w*0.3}" y1="{h*0.85}" x2="{w*0.7}" y2="{h*0.85}" stroke="rgb({r},{g},{b})" stroke-width="{max(3, w//30)}" stroke-linecap="round"/>
    </svg>'''

def _svg_people(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <circle cx="{w*0.35}" cy="{h*0.3}" r="{min(w,h)*0.12}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <path d="M{w*0.15} {h*0.85} L{w*0.15} {h*0.65} C{w*0.15} {h*0.5} {w*0.25} {h*0.4} {w*0.35} {h*0.4} C{w*0.45} {h*0.4} {w*0.55} {h*0.5} {w*0.55} {h*0.65} L{w*0.55} {h*0.85}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <circle cx="{w*0.7}" cy="{h*0.3}" r="{min(w,h)*0.1}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <path d="M{w*0.55} {h*0.85} L{w*0.55} {h*0.7} C{w*0.55} {h*0.58} {w*0.62} {h*0.5} {w*0.7} {h*0.5} C{w*0.78} {h*0.5} {w*0.85} {h*0.58} {w*0.85} {h*0.7} L{w*0.85} {h*0.85}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
    </svg>'''

def _svg_book(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <path d="M{w*0.2} {h*0.1} L{w*0.2} {h*0.9} M{w*0.8} {h*0.1} L{w*0.8} {h*0.9}" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//40)}" fill="none"/>
      <path d="M{w*0.2} {h*0.1} Q{w*0.5} {h*0.0} {w*0.8} {h*0.1}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <path d="M{w*0.2} {h*0.9} Q{w*0.5} {h*0.8} {w*0.8} {h*0.9}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <line x1="{w*0.35}" y1="{h*0.2}" x2="{w*0.5}" y2="{h*0.18}" stroke="rgb({r},{g},{b})" stroke-width="{max(1, w//50)}"/>
      <line x1="{w*0.35}" y1="{h*0.35}" x2="{w*0.55}" y2="{h*0.33}" stroke="rgb({r},{g},{b})" stroke-width="{max(1, w//50)}"/>
    </svg>'''

def _svg_gear(size, color):
    w, h = size
    r, g, b = color
    cx, cy = w/2, h/2
    R = min(w,h)*0.35
    r_small = R*0.6
    teeth = 8
    points = []
    for i in range(teeth*2):
        angle = math.radians(i * 360 / (teeth*2))
        radius = R if i % 2 == 0 else r_small
        points.append(f"{cx + math.cos(angle)*radius},{cy + math.sin(angle)*radius}")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <polygon points="{" ".join(points)}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linejoin="round"/>
      <circle cx="{cx}" cy="{cy}" r="{R*0.35}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <circle cx="{cx}" cy="{cy}" r="{max(3, w//25)}" fill="rgb({r},{g},{b})"/>
    </svg>'''

def _svg_trophy(size, color):
    w, h = size
    r, g, b = color
    cx = w/2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <path d="M{w*0.3} {h*0.8} L{w*0.7} {h*0.8}" stroke="rgb({r},{g},{b})" stroke-width="{max(3, w//30)}" stroke-linecap="round"/>
      <line x1="{w*0.5}" y1="{h*0.8}" x2="{w*0.5}" y2="{h*0.9}" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
      <line x1="{w*0.35}" y1="{h*0.9}" x2="{w*0.65}" y2="{h*0.9}" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linecap="round"/>
      <path d="M{w*0.3} {h*0.12} L{w*0.3} {h*0.45} C{w*0.3} {h*0.65} {w*0.5} {h*0.7} {w*0.5} {h*0.7} C{w*0.5} {h*0.7} {w*0.7} {h*0.65} {w*0.7} {h*0.45} L{w*0.7} {h*0.12} Z" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linejoin="round"/>
      <path d="M{w*0.25} {h*0.15} L{w*0.2} {h*0.15} C{w*0.12} {h*0.15} {w*0.1} {h*0.25} {w*0.15} {h*0.3} L{w*0.2} {h*0.35}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linecap="round"/>
      <path d="M{w*0.75} {h*0.15} L{w*0.8} {h*0.15} C{w*0.88} {h*0.15} {w*0.9} {h*0.25} {w*0.85} {h*0.3} L{w*0.8} {h*0.35}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linecap="round"/>
      <line x1="{w*0.5}" y1="{h*0.3}" x2="{w*0.5}" y2="{h*0.55}" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}"/>
    </svg>'''

def _svg_shield(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <path d="M{w*0.5} {h*0.05} L{w*0.9} {h*0.15} L{w*0.9} {h*0.45} C{w*0.9} {h*0.7} {w*0.5} {h*0.95} {w*0.5} {h*0.95} C{w*0.5} {h*0.95} {w*0.1} {h*0.7} {w*0.1} {h*0.45} L{w*0.1} {h*0.15} Z" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//35)}" stroke-linejoin="round"/>
      <polyline points="{w*0.35},{h*0.45} {w*0.45},{h*0.55} {w*0.65},{h*0.35}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(3, w//28)}" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>'''

def _svg_hand_pointer(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <path d="M{w*0.5} {h*0.1} L{w*0.5} {h*0.5} M{w*0.5} {h*0.1} C{w*0.45} {h*0.08} {w*0.38} {h*0.12} {w*0.38} {h*0.2} L{w*0.38} {h*0.35} C{w*0.38} {h*0.28} {w*0.32} {h*0.22} {w*0.3} {h*0.3} L{w*0.25} {h*0.5} C{w*0.22} {h*0.58} {w*0.25} {h*0.65} {w*0.32} {h*0.68} L{w*0.45} {h*0.75} C{w*0.48} {h*0.77} {w*0.52} {h*0.77} {w*0.55} {h*0.75} L{w*0.68} {h*0.68} C{w*0.75} {h*0.65} {w*0.78} {h*0.58} {w*0.75} {h*0.5} L{w*0.7} {h*0.35} C{w*0.68} {h*0.28} {w*0.62} {h*0.3} {w*0.62} {h*0.38} L{w*0.62} {h*0.5}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(2, w//30)}" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>'''

def _svg_arrow_up(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <line x1="{w*0.5}" y1="{h*0.9}" x2="{w*0.5}" y2="{h*0.15}" stroke="rgb({r},{g},{b})" stroke-width="{max(4, w//20)}" stroke-linecap="round"/>
      <polyline points="{w*0.25},{h*0.35} {w*0.5},{h*0.1} {w*0.75},{h*0.35}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(4, w//20)}" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>'''

def _svg_default_icon(size, color):
    w, h = size
    r, g, b = color
    cx, cy = w/2, h/2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <circle cx="{cx}" cy="{cy}" r="{min(w,h)*0.3}" fill="none" stroke="rgb({r},{g},{b})" stroke-width="{max(3, w//28)}"/>
      <circle cx="{cx}" cy="{cy}" r="{min(w,h)*0.08}" fill="rgb({r},{g},{b})"/>
    </svg>'''


def svg_to_image(svg_string, size=(120, 120)):
    """Convert SVG string to a PIL Image using cairosvg or simple fallback."""
    try:
        import cairosvg
        png_data = cairosvg.svg2png(bytestring=svg_string.encode(), output_width=size[0], output_height=size[1])
        from io import BytesIO
        return Image.open(BytesIO(png_data)).convert("RGBA")
    except ImportError:
        # Fallback: render as a simple shape using Pillow
        return _svg_fallback_render(svg_string, size)


def _svg_fallback_render(svg_string, size):
    """Render simple geometric SVG to Pillow image (handles basic shapes)."""
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    w, h = size
    
    # Parse basic elements from SVG text
    r, g, b = 44, 44, 62  # default ink
    
    import re
    # Extract color
    color_match = re.search(r'stroke="rgb\((\d+),(\d+),(\d+)\)', svg_string)
    if color_match:
        r, g, b = int(color_match.group(1)), int(color_match.group(2)), int(color_match.group(3))
    
    stroke_width = 3
    sw_match = re.search(r'stroke-width="(\d+)"', svg_string)
    if sw_match:
        stroke_width = int(sw_match.group(1))
    
    # Detect icon type by checking for specific SVG paths
    # Default: draw a centered stylized shape based on the file content
    cx, cy = w/2, h/2
    
    # Draw a simple abstract geometric icon based on color
    for _ in range(3):
        offset_x = random.randint(-5, 5)
        offset_y = random.randint(-5, 5)
        s = min(w, h) * 0.25
        draw.ellipse(
            [cx - s + offset_x, cy - s + offset_y, cx + s + offset_x, cy + s + offset_y],
            outline=(r, g, b, 200), width=stroke_width
        )
    
    return img


# ── HAND CURSOR ───────────────────────────────────────────────────────────────

def create_hand_cursor(size=(60, 80)):
    """Create a hand-drawing cursor PNG image (marker pen in hand)."""
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    w, h = size
    
    # Simple hand shape
    # Palm
    draw.ellipse([w*0.15, h*0.25, w*0.85, h*0.75], fill=(255, 213, 184, 220))
    # Thumb
    draw.ellipse([w*0.05, h*0.35, w*0.3, h*0.55], fill=(255, 213, 184, 220))
    # Fingers
    draw.ellipse([w*0.2, h*0.05, w*0.4, h*0.3], fill=(255, 213, 184, 220))
    draw.ellipse([w*0.35, h*0.02, w*0.55, h*0.28], fill=(255, 213, 184, 220))
    draw.ellipse([w*0.5, h*0.05, w*0.7, h*0.3], fill=(255, 213, 184, 220))
    draw.ellipse([w*0.65, h*0.15, w*0.85, h*0.35], fill=(255, 213, 184, 220))
    # Marker pen
    draw.rectangle([w*0.7, h*0.2, w*0.78, h*0.6], fill=(44, 44, 62, 230))
    # Pen tip
    draw.polygon([(w*0.74, h*0.18), (w*0.74, h*0.05), (w*0.76, h*0.18)], fill=(44, 44, 62, 230))
    # Outline for definition
    draw.ellipse([w*0.15, h*0.25, w*0.85, h*0.75], outline=(180, 140, 120, 100), width=1)
    
    return img


# ── DRAWING EFFECTS ──────────────────────────────────────────────────────────

def interpolate_line(p1, p2, t):
    """Linearly interpolate between two points."""
    return (
        p1[0] + (p2[0] - p1[0]) * t,
        p1[1] + (p2[1] - p1[1]) * t
    )


def get_stroke_points(start, end, num_points=20, tremor=1.5):
    """Generate points along a line with slight tremor for hand-drawn feel."""
    points = []
    for i in range(num_points + 1):
        t = i / num_points
        x = start[0] + (end[0] - start[0]) * t + random.uniform(-tremor, tremor) * (1 - abs(t - 0.5) * 2)
        y = start[1] + (end[1] - start[1]) * t + random.uniform(-tremor, tremor) * (1 - abs(t - 0.5) * 2)
        points.append((x, y))
    return points


def get_bezier_points(p1, p2, cp1, cp2, num_points=30, tremor=1.0):
    """Cubic bezier interpolation with hand-drawn tremor."""
    points = []
    for i in range(num_points + 1):
        t = i / num_points
        mt = 1 - t
        x = (mt**3 * p1[0] + 3 * mt**2 * t * cp1[0] + 3 * mt * t**2 * cp2[0] + t**3 * p2[0])
        y = (mt**3 * p1[1] + 3 * mt**2 * t * cp1[1] + 3 * mt * t**2 * cp2[1] + t**3 * p2[1])
        # Add tremor
        x += random.uniform(-tremor, tremor)
        y += random.uniform(-tremor, tremor)
        points.append((x, y))
    return points


def draw_line_stroke(draw, points, color=(44, 44, 62), width=3, progress=1.0):
    """Draw a line stroke up to a progress point (0.0 to 1.0)."""
    if not points or progress <= 0:
        return
    
    n = len(points)
    last_idx = int(n * progress)
    last_idx = max(1, min(last_idx, n))
    
    for i in range(last_idx - 1):
        p1 = (int(points[i][0]), int(points[i][1]))
        p2 = (int(points[i+1][0]), int(points[i+1][1]))
        draw.line([p1, p2], fill=color, width=width)
    
    # Add slight opacity gradient at the leading edge for natural look
    if last_idx < n:
        frac = n * progress - (last_idx - 1)
        if frac > 0 and last_idx < n:
            alpha = int(255 * frac)
            p1 = (int(points[last_idx-1][0]), int(points[last_idx-1][1]))
            p2 = (int(points[min(last_idx, n-1)][0]), int(points[min(last_idx, n-1)][1]))
            draw.line([p1, p2], fill=(color[0], color[1], color[2], alpha), width=width)


def draw_tremble_line(draw, text, position, font, color=(44, 44, 62), progress=1.0):
    """Draw text with a 'handwritten' feel — slight rotation and character spacing variation."""
    # For now, use PIL text drawing
    x, y = position
    chars_to_show = int(len(text) * progress) if progress < 1.0 else len(text)
    if chars_to_show <= 0:
        return x, y
    
    visible_text = text[:chars_to_show]
    draw.text((x, y), visible_text, fill=color, font=font)
    return x + font.getlength(visible_text) if hasattr(font, 'getlength') else x + len(visible_text) * 15, y


def apply_texture_overlay(img):
    """Add a subtle paper texture to the whiteboard."""
    np_img = np.array(img)
    noise = np.random.randint(0, 8, img.size[:2][::-1] + (3,), dtype=np.uint8)
    np_img = np.clip(np_img.astype(np.int16) + noise.astype(np.int16), 0, 255).astype(np.uint8)
    return Image.fromarray(np_img)


# ── SCENE RENDERER ───────────────────────────────────────────────────────────

class WhiteboardScene:
    """Renders a single whiteboard scene with progressive drawing animation."""
    
    def __init__(self, scene_data, resolution=(1920, 1080), fps=30, draft=False):
        self.scene = scene_data
        self.res = resolution if not draft else RESOLUTIONS["draft"]
        self.fps = fps if not draft else 15
        self.draft = draft
        self.w, self.h = self.res
        self.canvas_color = BRAND["canvas"]
        self.ink_color = BRAND["draw_ink"]
        self.hand = create_hand_cursor(size=(50, 70))
        
    def render_to_frames(self, output_dir):
        """Render scene as a series of PNG frames."""
        scene_id = self.scene.get("id", f"scene-{uuid.uuid4().hex[:6]}")
        scene_dir = Path(output_dir) / scene_id
        scene_dir.mkdir(parents=True, exist_ok=True)
        
        duration = self.scene.get("duration_seconds", 10)
        draw_order = self.scene.get("draw_order", [])
        narration = self.scene.get("narration", "")
        
        total_frames = int(duration * self.fps)
        
        if not draw_order:
            # Scene with only text (narration)
            draw_order = [{"type": "text", "content": "No visual elements", "position": "center"}]
        
        # Calculate timing: distribute drawing across first 80% of frames
        draw_frames = int(total_frames * 0.8)
        hold_frames = total_frames - draw_frames
        
        elements_drawn = 0
        
        for frame_idx in range(total_frames):
            # Create fresh canvas each frame
            canvas = Image.new("RGB", self.res, self.canvas_color)
            draw = ImageDraw.Draw(canvas)
            
            # Calculate drawing progress
            if frame_idx < draw_frames:
                global_progress = frame_idx / draw_frames if draw_frames > 0 else 0
            else:
                global_progress = 1.0
            
            # Which elements should be visible at this progress
            total_elements = len(draw_order)
            elements_progress = global_progress * total_elements
            
            for elem_idx, elem in enumerate(draw_order):
                elem_progress_begin = elem_idx / total_elements
                elem_progress_end = (elem_idx + 1) / total_elements
                
                if global_progress < elem_progress_begin:
                    continue  # Not yet started
                
                # How far into this element are we? (0 to 1)
                if global_progress >= elem_progress_end:
                    elem_progress = 1.0  # Fully drawn
                else:
                    local_t = (global_progress - elem_progress_begin) / (1.0 / total_elements)
                    elem_progress = local_t
                
                self._render_element(draw, canvas, elem, elem_progress, frame_idx, total_frames)
            
            # Apply subtle paper texture
            if not self.draft:
                canvas = apply_texture_overlay(canvas)
            
            # Save frame
            frame_path = scene_dir / f"frame_{frame_idx:05d}.png"
            canvas.save(frame_path)
        
        return scene_dir
    
    def _render_element(self, draw, canvas, elem, progress, frame_idx, total_frames):
        """Render a single visual element with progressive drawing."""
        elem_type = elem.get("type", "text")
        content = elem.get("content", "")
        position = elem.get("position", "center")
        color = self._get_color(elem.get("color", "draw_ink"))
        size = elem.get("size", 36)
        
        # Get position coordinates
        pos = self._get_position(position, elem)
        
        if elem_type == "text":
            font = _find_font(size)
            draw_tremble_line(draw, content, pos, font, color, progress)
        
        elif elem_type == "heading":
            font = _find_font(size, bold=True)
            draw_tremble_line(draw, content, pos, font, color, progress)
        
        elif elem_type == "icon":
            desc = elem.get("description", "default")
            icon_size = size if isinstance(size, (list, tuple)) else (120, 120)
            svg = generate_svg_icon(desc, icon_size, color)
            icon_img = svg_to_image(svg, icon_size)
            
            # Apply progressive reveal
            if progress < 1.0:
                # Cut the icon horizontally based on progress
                cut_y = int(icon_img.height * progress)
                icon_img = icon_img.crop((0, 0, icon_img.width, cut_y))
            
            px, py = int(pos[0]), int(pos[1])
            canvas.paste(icon_img, (px, py), icon_img if icon_img.mode == 'RGBA' else None)
            
            # Draw hand cursor if partially drawn
            if progress < 1.0 and progress > 0:
                self._draw_hand_at(canvas, 
                    (px + icon_img.width//2, py + cut_y) if progress < 1.0 else 
                    (px + icon_img.width//2, py + icon_img.height))
        
        elif elem_type == "list":
            items = elem.get("items", [])
            font = _find_font(size)
            list_pos = pos
            for item_idx, item in enumerate(items[:int(len(items) * progress) + 1] if progress < 1.0 else items):
                item_progress = min(1.0, max(0, (progress * len(items)) - item_idx))
                if item_progress > 0:
                    bullet = "• "
                    draw_tremble_line(draw, bullet + item, list_pos, font, color, item_progress)
                    list_pos = (list_pos[0], list_pos[1] + int(size * 1.5))
    
    def _get_color(self, color_name):
        """Get RGB tuple from color name or direct RGB."""
        if isinstance(color_name, (list, tuple)):
            return tuple(color_name)
        return BRAND.get(color_name, BRAND["draw_ink"])
    
    def _get_position(self, position, elem=None):
        """Convert position string to (x, y) coordinates."""
        w, h = self.w, self.h
        margins = {"l": 120, "r": 120, "t": 80, "b": 80}
        
        positions = {
            "center": (w//2 - 200, h//2 - 20),
            "top": (w//2 - 200, margins["t"]),
            "top_left": (margins["l"], margins["t"]),
            "top_right": (w - 400, margins["t"]),
            "middle_left": (margins["l"], h//2 - 20),
            "middle_right": (w - 400, h//2 - 20),
            "bottom_left": (margins["l"], h - 100),
            "bottom_right": (w - 400, h - 100),
            "below_title": (w//2 - 200, margins["t"] + 80),
            "right": (w * 0.55, h//2 - 50),
            "left": (margins["l"], h//2 - 50),
            "title": (w//2 - 250, margins["t"] + 20),
            "subtitle": (w//2 - 250, margins["t"] + 90),
        }
        
        if position in positions:
            return positions[position]
        
        # Check if it's a custom position with x/y
        if isinstance(position, (list, tuple)) and len(position) == 2:
            return tuple(position)
        
        return positions["center"]
    
    def _draw_hand_at(self, canvas, position):
        """Draw the hand cursor at a given position."""
        if not hasattr(self, 'hand') or self.hand is None:
            return
        hand_w, hand_h = self.hand.size
        px = int(position[0] - hand_w * 0.3)
        py = int(position[1] - hand_h * 0.8)
        
        # Only draw if within canvas bounds
        if 0 <= px < self.w - 10 and 0 <= py < self.h - 10:
            canvas.paste(self.hand, (px, py), self.hand)


# ── VIDEO GENERATION ─────────────────────────────────────────────────────────

def frames_to_video(frame_dir, output_path, fps=30, audio_path=None):
    """Convert rendered frames to MP4 video using MoviePy or OpenCV."""
    frames = sorted(Path(frame_dir).glob("*.png"))
    if not frames:
        print(f"  WARNING: No frames found in {frame_dir}")
        return None
    
    if HAS_MOVIEPY:
        return _frames_to_video_moviepy(frames, output_path, fps, audio_path)
    elif HAS_CV2:
        return _frames_to_video_cv2(frames, output_path, fps, audio_path)
    else:
        print("  ERROR: Neither MoviePy nor OpenCV available for video encoding")
        return None


def _frames_to_video_moviepy(frames, output_path, fps, audio_path=None):
    """Use MoviePy to create video from frame images."""
    from moviepy import ImageClip, concatenate_videoclips, CompositeAudioClip
    
    frame_duration = 1.0 / fps
    clips = []
    
    for f in frames:
        clip = ImageClip(str(f), duration=frame_duration)
        clips.append(clip)
    
    if not clips:
        return None
    
    video = concatenate_videoclips(clips, method="chain")
    video = video.with_fps(fps)
    
    if audio_path and os.path.exists(audio_path):
        audio = AudioFileClip(audio_path)
        if audio.duration < video.duration:
            # Loop audio if needed
            from moviepy import concatenate_audioclips
            audio = concatenate_audioclips([audio] * int(video.duration / audio.duration + 1))
        audio = audio.subclip(0, min(audio.duration, video.duration))
        video = video.with_audio(audio)
    
    video.write_videofile(str(output_path), codec="libx264", audio_codec="aac",
                          preset="medium" if not fps < 20 else "ultrafast",
                          logger=None)
    return output_path


def _frames_to_video_cv2(frames, output_path, fps, audio_path=None):
    """Use OpenCV to create video from frame images."""
    first_frame = Image.open(frames[0])
    w, h = first_frame.size
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(str(output_path), fourcc, fps, (w, h))
    
    for f in frames:
        frame = cv2.imread(str(f))
        if frame is not None:
            out.write(frame)
    
    out.release()
    
    # Add audio if provided
    if audio_path and os.path.exists(audio_path):
        import subprocess
        temp_path = output_path.with_suffix(".noaudio.mp4")
        output_path.rename(temp_path)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(temp_path), "-i", audio_path,
            "-c:v", "copy", "-c:a", "aac", "-shortest",
            str(output_path)
        ], capture_output=True)
        temp_path.unlink()
    
    return output_path


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Whiteboard Animation Renderer")
    parser.add_argument("--script", required=True, help="Path to scene JSON script")
    parser.add_argument("--scene", help="Render only this scene ID")
    parser.add_argument("--output", default="whiteboard_output", help="Output directory for videos")
    parser.add_argument("--draft", action="store_true", help="Draft quality (faster)")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second")
    parser.add_argument("--resolution", default="1080p", choices=["1080p", "720p", "draft"])
    
    args = parser.parse_args()
    
    with open(args.script) as f:
        script = json.load(f)
    
    scenes = script.get("scenes", [])
    if args.scene:
        scenes = [s for s in scenes if s.get("id") == args.scene]
    
    resolution = RESOLUTIONS.get(args.resolution, (1920, 1080))
    if args.draft:
        resolution = RESOLUTIONS["draft"]
    
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"🎬 Whiteboard Animation Renderer")
    print(f"   Resolution: {resolution[0]}x{resolution[1]}")
    print(f"   FPS: {args.fps if not args.draft else 15}")
    print(f"   Scenes: {len(scenes)}")
    print()
    
    for scene in scenes:
        scene_id = scene.get("id", "unknown")
        narration = scene.get("narration", "")[:60]
        duration = scene.get("duration_seconds", 10)
        
        print(f"  Rendering scene: {scene_id}")
        print(f"    Duration: {duration}s")
        print(f"    Narration: {narration}...")
        
        renderer = WhiteboardScene(scene, resolution, args.fps, args.draft)
        frame_dir = renderer.render_to_frames(output_dir)
        
        scene_output = output_dir / f"{scene_id}.mp4"
        print(f"    Frames: {len(list(frame_dir.glob('*.png')))}")
        
        audio_path = Path("audio") / f"{scene_id}.wav"
        if not audio_path.exists():
            audio_path = None
        
        result = frames_to_video(frame_dir, scene_output, args.fps, audio_path)
        
        if result:
            print(f"    ✅ Video: {scene_output}")
        print()
    
    print("✅ All scenes rendered.")


if __name__ == "__main__":
    main()
