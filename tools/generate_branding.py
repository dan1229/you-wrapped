#!/usr/bin/env python3
"""
Generate branding assets for Digital Life Wrapped
Creates favicon and app icons with a wrapped/analytics theme
"""

from PIL import Image, ImageDraw
from pathlib import Path


def create_wrapped_icon(size=512):
    """Create a wrapped-style icon with gradient and modern design."""
    # Create a new image with transparent background
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Define colors - inspired by Spotify Wrapped gradient
    colors = {
        "primary": "#FF6B6B",  # Warm coral
        "secondary": "#4ECDC4",  # Teal
        "accent": "#FFD93D",  # Golden yellow
        "dark": "#2D3436",  # Dark gray
        "light": "#FFFFFF",  # White
    }

    # Create gradient background
    for i in range(size):
        # Create a diagonal gradient effect
        progress = i / size
        r1, g1, b1 = tuple(int(c) for c in bytes.fromhex(colors["primary"][1:]))
        r2, g2, b2 = tuple(int(c) for c in bytes.fromhex(colors["secondary"][1:]))

        r = int(r1 * (1 - progress) + r2 * progress)
        g = int(g1 * (1 - progress) + g2 * progress)
        b = int(b1 * (1 - progress) + b2 * progress)

        draw.rectangle([(0, i), (size, i + 1)], fill=(r, g, b, 255))

    # Add circular frame
    padding = size // 8
    draw.ellipse(
        [(padding, padding), (size - padding, size - padding)],
        outline=colors["light"],
        width=size // 20,
    )

    # Draw wrapped spiral/wave pattern
    center_x = size // 2
    center_y = size // 2

    # Create concentric arcs to represent "wrapped" concept
    for i in range(3):
        offset = i * (size // 10)
        arc_box = [
            padding + offset,
            padding + offset,
            size - padding - offset,
            size - padding - offset,
        ]

        # Draw partial arcs
        draw.arc(arc_box, start=30, end=150, fill=colors["light"], width=size // 25)
        draw.arc(arc_box, start=210, end=330, fill=colors["accent"], width=size // 25)

    # Add central element - stylized "W" for Wrapped
    # Draw a simple "W" using lines
    w_points = [
        (center_x - size // 6, center_y - size // 10),
        (center_x - size // 12, center_y + size // 10),
        (center_x, center_y - size // 20),
        (center_x + size // 12, center_y + size // 10),
        (center_x + size // 6, center_y - size // 10),
    ]

    # Draw the W with thick lines
    for i in range(len(w_points) - 1):
        draw.line(
            [w_points[i], w_points[i + 1]], fill=colors["light"], width=size // 20
        )

    # Add subtle dots for data points
    dot_positions = [
        (padding * 2, padding * 2),
        (size - padding * 2, padding * 2),
        (padding * 2, size - padding * 2),
        (size - padding * 2, size - padding * 2),
    ]

    for pos in dot_positions:
        draw.ellipse(
            [
                (pos[0] - size // 40, pos[1] - size // 40),
                (pos[0] + size // 40, pos[1] + size // 40),
            ],
            fill=colors["accent"],
        )

    return img


def generate_favicon(base_image, output_dir):
    """Generate favicon.ico with multiple sizes."""
    favicon_sizes = [16, 32, 48, 64, 128, 256]

    # Create favicon directory
    favicon_dir = Path(output_dir) / "favicon"
    favicon_dir.mkdir(parents=True, exist_ok=True)

    # Generate individual PNG files
    images = []
    for size in favicon_sizes:
        resized = base_image.resize((size, size), Image.Resampling.LANCZOS)

        # Save individual PNG
        resized.save(favicon_dir / f"favicon-{size}x{size}.png", "PNG")
        images.append(resized)

        # Also save standard favicon sizes
        if size == 16:
            resized.save(output_dir / "favicon-16x16.png", "PNG")
        elif size == 32:
            resized.save(output_dir / "favicon-32x32.png", "PNG")

    # Save as .ico with multiple sizes
    images[0].save(
        output_dir / "favicon.ico", format="ICO", sizes=[(s, s) for s in favicon_sizes]
    )

    print(f"✅ Generated favicon.ico with {len(favicon_sizes)} sizes")


def generate_app_icons(base_image, output_dir):
    """Generate app icons in various sizes."""
    app_icon_sizes = {
        "apple-touch-icon.png": 180,
        "icon-192x192.png": 192,  # Android Chrome
        "icon-512x512.png": 512,  # Android Chrome
        "icon-256x256.png": 256,  # Windows
        "icon-128x128.png": 128,  # Standard
        "icon-64x64.png": 64,  # Standard
        "social-card.png": 1200,  # Social media preview (1200x630)
    }

    icons_dir = Path(output_dir) / "icons"
    icons_dir.mkdir(parents=True, exist_ok=True)

    for filename, size in app_icon_sizes.items():
        if filename == "social-card.png":
            # Create social media card (16:9 ratio)
            social_img = Image.new("RGBA", (1200, 630), (0, 0, 0, 0))

            # Gradient background
            draw = ImageDraw.Draw(social_img)
            for i in range(630):
                progress = i / 630
                r = int(255 * (1 - progress * 0.3))
                g = int(107 + (205 - 107) * progress)
                b = int(107 + (196 - 107) * progress)
                draw.rectangle([(0, i), (1200, i + 1)], fill=(r, g, b, 255))

            # Place icon in center-left
            icon_resized = base_image.resize((400, 400), Image.Resampling.LANCZOS)
            social_img.paste(icon_resized, (100, 115), icon_resized)

            # Add text on the right
            draw = ImageDraw.Draw(social_img)
            draw.text((600, 250), "Digital Life", fill=(255, 255, 255, 255), font=None)
            draw.text((600, 320), "WRAPPED", fill=(255, 255, 255, 255), font=None)

            social_img.save(icons_dir / filename, "PNG")
        else:
            resized = base_image.resize((size, size), Image.Resampling.LANCZOS)
            resized.save(icons_dir / filename, "PNG")

            # Save Apple touch icon in root
            if filename == "apple-touch-icon.png":
                resized.save(output_dir / filename, "PNG")

    print(f"✅ Generated {len(app_icon_sizes)} app icons")


def generate_manifest_json(output_dir):
    """Generate manifest.json for PWA support."""
    manifest = {
        "name": "Digital Life Wrapped",
        "short_name": "Life Wrapped",
        "description": "Your personal analytics year in review",
        "start_url": "/",
        "display": "standalone",
        "theme_color": "#FF6B6B",
        "background_color": "#2D3436",
        "icons": [
            {
                "src": "/web/assets/icons/icon-64x64.png",
                "sizes": "64x64",
                "type": "image/png",
            },
            {
                "src": "/web/assets/icons/icon-128x128.png",
                "sizes": "128x128",
                "type": "image/png",
            },
            {
                "src": "/web/assets/icons/icon-192x192.png",
                "sizes": "192x192",
                "type": "image/png",
            },
            {
                "src": "/web/assets/icons/icon-256x256.png",
                "sizes": "256x256",
                "type": "image/png",
            },
            {
                "src": "/web/assets/icons/icon-512x512.png",
                "sizes": "512x512",
                "type": "image/png",
            },
        ],
    }

    import json

    with open(output_dir / "manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)

    print("✅ Generated manifest.json")


def main():
    """Generate all branding assets."""
    # Set up output directory
    project_root = Path(__file__).parent.parent
    output_dir = project_root / "web" / "assets"
    output_dir.mkdir(parents=True, exist_ok=True)

    print("🎨 Generating Digital Life Wrapped branding assets...")

    # Create the base icon
    base_icon = create_wrapped_icon(512)

    # Save the base icon
    base_icon.save(output_dir / "logo.png", "PNG")
    print("✅ Generated logo.png")

    # Generate favicon
    generate_favicon(base_icon, output_dir)

    # Generate app icons
    generate_app_icons(base_icon, output_dir)

    # Generate manifest.json
    generate_manifest_json(output_dir)

    print(f"\n🎉 All branding assets generated in: {output_dir}")
    print("\nGenerated files:")
    print("  - favicon.ico (multi-size)")
    print("  - favicon-16x16.png")
    print("  - favicon-32x32.png")
    print("  - apple-touch-icon.png")
    print("  - logo.png (main logo)")
    print("  - manifest.json (PWA manifest)")
    print("  - icons/ (various sizes)")
    print("  - favicon/ (additional favicon sizes)")


if __name__ == "__main__":
    main()
