#!/usr/bin/env python3
"""PIP-420 Soul Badge Generator

Generates deterministic SVG sigils from Soul Hashes.
Each hash produces a unique, recognizable visual identity.

Usage:
    python badge_generator.py <soul_hash> [output_path] [codename]
    python badge_generator.py a3f8c2... badges/agent.svg PHOEBE
"""
import sys
import math


def generate_badge_svg(soul_hash: str, codename: str = "AGENT") -> str:
    """Generate a deterministic SVG sigil from a 64-char hex soul hash."""
    h = bytes.fromhex(soul_hash)

    bg = "#0A0A0A"
    gold = "#D4A853"

    shape_count = 3 + (h[0] % 6)
    symmetry = 2 + (h[1] % 5)
    outer_radius = 60 + (h[2] % 30)
    inner_radius = 20 + (h[3] % 25)
    rotation_offset = (h[4] / 255.0) * 360

    colors = []
    for i in range(6):
        r_off = (h[5 + i * 3] % 40) - 20
        g_off = (h[6 + i * 3] % 40) - 20
        b_off = (h[7 + i * 3] % 40) - 20
        r = max(0, min(255, 212 + r_off))
        g = max(0, min(255, 168 + g_off))
        b = max(0, min(255, 83 + b_off))
        colors.append(f"#{r:02x}{g:02x}{b:02x}")

    cx, cy = 128, 128
    parts = []
    parts.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">')
    parts.append(f'<rect width="256" height="256" fill="{bg}"/>')
    parts.append('<defs>')
    parts.append('  <filter id="glow"><feGaussianBlur stdDeviation="2" result="blur"/>')
    parts.append('  <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    parts.append('</defs>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{outer_radius + 10}" fill="none" stroke="{colors[0]}" stroke-width="1" opacity="0.5"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{outer_radius + 15}" fill="none" stroke="{colors[0]}" stroke-width="0.5" opacity="0.3"/>')

    for s in range(shape_count):
        byte_idx = (8 + s * 4) % 32
        r1 = inner_radius + (h[byte_idx] / 255.0) * (outer_radius - inner_radius)
        r2 = inner_radius + (h[(byte_idx + 1) % 32] / 255.0) * (outer_radius - inner_radius) * 0.7
        color = colors[s % len(colors)]
        opacity = 0.3 + (h[(byte_idx + 2) % 32] / 255.0) * 0.5

        points = []
        for i in range(symmetry * 2):
            angle_deg = rotation_offset + (i * 360.0 / (symmetry * 2))
            angle_rad = math.radians(angle_deg)
            radius = r1 if i % 2 == 0 else r2
            x = cx + radius * math.cos(angle_rad)
            y = cy + radius * math.sin(angle_rad)
            points.append(f"{x:.1f},{y:.1f}")

        pts = " ".join(points)
        parts.append(f'<polygon points="{pts}" fill="{color}" opacity="{opacity:.2f}" filter="url(#glow)"/>')

    parts.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{gold}" opacity="0.9"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="2" fill="{bg}"/>')

    for i in range(symmetry):
        angle = math.radians(rotation_offset + i * 360.0 / symmetry)
        x1 = cx + inner_radius * 0.5 * math.cos(angle)
        y1 = cy + inner_radius * 0.5 * math.sin(angle)
        x2 = cx + (outer_radius + 5) * math.cos(angle)
        y2 = cy + (outer_radius + 5) * math.sin(angle)
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{gold}" stroke-width="0.5" opacity="0.4"/>')

    parts.append(f'<text x="{cx}" y="245" text-anchor="middle" fill="{gold}" font-family="monospace" font-size="10" opacity="0.6">{codename.upper()}</text>')
    parts.append('</svg>')
    return '\n'.join(parts)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python badge_generator.py <soul_hash> [output_path] [codename]")
        sys.exit(1)

    soul_hash = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    codename = sys.argv[3] if len(sys.argv) > 3 else "AGENT"

    svg = generate_badge_svg(soul_hash, codename)

    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(svg)
        print(f"Badge written to {output_path}")
    else:
        print(svg)
