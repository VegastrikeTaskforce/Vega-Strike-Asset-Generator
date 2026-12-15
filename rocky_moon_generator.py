#Wie du Varianten herstellst (Beispiele)

#1. Original-Nachbau (Standard):

#```bash
#python rocky_moon_generator.py --seed 42 --craters 200 --bands 6 --glitch

#2. Ein "Mars" (Rötliche Töne, tiefere Krater):

#```bash
#python rocky_moon_generator.py --seed 101 --craters 300 --color-dark "#3b0a00" --color-base "#a83a1c" --color-accent "#d86a3f" --color-light "#f0b596" --glitch

#3. Ein "Eismond" (Enceladus-Style, bläulich/weiß):

#```bash
#python rocky_moon_generator.py --seed 55 --craters 80 --color-dark "#1a2b3c" --color-base "#7b9eb3" --color-accent "#d1e8f0" --color-light "#ffffff" --bands 0

#4. Eine perfekte, nahtlose Kugel ohne Artefakte:

#```bash
#python rocky_moon_generator.py --seed 777 --bands 0

#(Lässt --glitch weg und setzt --bands 0, um ein sauberes Mesh für 3D-Engines ohne schwarze Ränder zu bekommen).

#5. Eine vulkanische Hölle (Io-Style, Gelb/Orange/Schwarz, sehr rau):

#```bash
#python rocky_moon_generator.py --seed 1234 --craters 400 --blur 1 --color-dark "#111111" --color-base "#ff8c00" --color-accent "#ffd700" --color-light "#ffffcc"

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LightSource
from scipy.ndimage import gaussian_filter
import argparse

def generate_fractal_noise(width, height, octaves, blur_radius, seed):
    """Generiert nahtloses, fraktales Rauschen für felsige Strukturen."""
    np.random.seed(seed)
    noise = np.zeros((height, width))
    amplitude = 1.0
    
    for i in range(octaves):
        octave_noise = np.random.rand(height, width)
        # mode='wrap' sorgt für Nahtlosigkeit an den X-Rändern
        smoothed = gaussian_filter(octave_noise, sigma=blur_radius / (i + 1), mode='wrap')
        noise += smoothed * amplitude
        amplitude *= 0.5
        
    return (noise - np.min(noise)) / (np.max(noise) - np.min(noise))

def add_craters(height, width, num_craters, min_radius, max_radius, seed):
    """Fügt zufällige Krater mit nahtlosem X-Wrap hinzu."""
    np.random.seed(seed + 100)
    crater_map = np.zeros((height, width))
    
    # Koordinaten-Gitter erstellen
    X, Y = np.ogrid[:height, :width]
    
    for _ in range(num_craters):
        # Zufälliges Zentrum
        cx = np.random.randint(0, width)
        cy = np.random.randint(0, height)
        radius = np.random.randint(min_radius, max_radius)
        
        # Distanzberechnung mit X-Wrap-Around (für nahtlose Textur)
        dx = np.minimum(np.abs(X - cx), width - np.abs(X - cx))
        dy = np.abs(Y - cy)
        dist = np.sqrt(dx**2 + dy**2)
        
        # Krater-Profil (innen dunkel, außen heller Rand)
        crater_mask = dist < radius
        rim_mask = (dist >= radius) & (dist < radius * 1.2)
        
        # Krater vertiefen (dunkel) und Wall erhöhen (hell)
        crater_map[crater_mask] -= (1 - dist[crater_mask] / radius) * 0.5
        crater_map[rim_mask] += 0.1
        
    return crater_map

def generate_rocky_texture(seed, colors, crater_count, vertical_bands, polar_glitch, blur_radius=3, resolution=(1024, 512)):
    """
    Generiert eine 2:1 Equirectangular felsige Planetentextur mit Panorama-Artefakten.
    """
    width, height = resolution
    
    # 1. Felsige Grundstruktur
    # Weniger Blur, mehr Octaves für rauen Fels
    base_noise = generate_fractal_noise(width, height, octaves=5, blur_radius=blur_radius, seed=seed)
    
    # 2. Krater hinzufügen
    craters = add_craters(height, width, num_craters=crater_count, min_radius=3, max_radius=15, seed=seed)
    
    # 3. Vertikale Streifen (Panorama-Stitching-Artefakte)
    banding = np.ones((height, width))
    if vertical_bands > 0:
        # Teile die Breite in Segmente
        segment_width = width // vertical_bands
        for i in range(vertical_bands):
            # Zufälliger Helligkeits-Offset pro Segment
            np.random.seed(seed + i)
            offset = np.random.uniform(-0.1, 0.1)
            banding[:, i*segment_width:(i+1)*segment_width] += offset
            
    # 4. Höhenkarte kombinieren
    elevation = base_noise + craters
    elevation = elevation * banding # Bänder einrechnen
    elevation = (elevation - np.min(elevation)) / (np.max(elevation) - np.min(elevation))

    # 5. Farb-Mapping
    def hex_to_rgb(hex_str): return mcolors.to_rgb(hex_str)
    
    color_points = [
        (0.0, hex_to_rgb(colors['dark'])),       # Krater/Tiefen
        (0.4, hex_to_rgb(colors['base'])),       # Grundfarbe (Ocker)
        (0.7, hex_to_rgb(colors['accent'])),     # Highlights (Gold)
        (1.0, hex_to_rgb(colors['light']))       # Extreme Highlights
    ]
    cmap = mcolors.LinearSegmentedColormap.from_list("rocky_moon", color_points)

    # 6. 3D-Beleuchtung (Relief)
    ls = LightSource(azdeg=315, altdeg=45)
    rgb_image = cmap(elevation)
    # Vert_exag erhöht den Schattenwurf der Krater
    shaded_rgb = ls.shade_rgb(rgb_image, elevation, vert_exag=4, blend_mode='soft')

    # 7. Polar-Glitch (Schwarze Zacken oben/unten)
    if polar_glitch:
        np.random.seed(seed + 999)
        # Erzeuge ein hochfrequentes Rauschen für die Zacken
        glitch_noise = np.random.rand(width)
        glitch_noise = gaussian_filter(glitch_noise, sigma=2)
        
        # Oben
        top_mask_limit = (glitch_noise * height * 0.08).astype(int)
        for x in range(width):
            shaded_rgb[0:top_mask_limit[x], x] = [0, 0, 0]
            
        # Unten
        np.random.seed(seed + 1000)
        glitch_noise_bottom = np.random.rand(width)
        glitch_noise_bottom = gaussian_filter(glitch_noise_bottom, sigma=2)
        bottom_mask_limit = (glitch_noise_bottom * height * 0.08).astype(int)
        for x in range(width):
            shaded_rgb[height-bottom_mask_limit[x]:height, x] = [0, 0, 0]

    # 8. Plotten und Speichern
    fig, ax = plt.subplots(figsize=(16, 8), facecolor='black')
    ax.imshow(shaded_rgb, interpolation='lanczos')
    ax.axis('off')
    
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.title(f"2:1 Rocky Moon Texture | Seed: {seed}", color='white', loc='right', fontsize=10, alpha=0.7)
    
    filename = f"rocky_moon_seed_{seed}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Textur gespeichert als: {filename}")
    
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generiere eine 2:1 felsige Planeten-Textur.")
    
    parser.add_argument('--seed', type=int, default=42, help='Zufalls-Seed für Gelände und Krater')
    parser.add_argument('--craters', type=int, default=150, help='Anzahl der Krater (Standard: 150)')
    parser.add_argument('--bands', type=int, default=5, help='Anzahl der vertikalen Panorama-Streifen (0 = aus)')
    parser.add_argument('--glitch', action='store_true', help='Aktiviert die schwarzen Polar-Zacken oben/unten')
    parser.add_argument('--blur', type=int, default=2, help='Weichzeichnung (niedrig = rauer)')
    
    # Farben (Standardwerte entsprechen dem Referenzbild)
    parser.add_argument('--color-dark', type=str, default='#2b1d0e', help='Dunkle Krater/Schatten')
    parser.add_argument('--color-base', type=str, default='#c2a350', help='Grundfarbe (Ocker)')
    parser.add_argument('--color-accent', type=str, default='#e8d18f', help='Akzentfarbe (Goldgelb)')
    parser.add_argument('--color-light', type=str, default='#fdf6d8', help='Helle Highlights')

    args = parser.parse_args()

    color_config = {
        'dark': args.color_dark,
        'base': args.color_base,
        'accent': args.color_accent,
        'light': args.color_light
    }

    generate_rocky_texture(
        seed=args.seed, 
        colors=color_config, 
        crater_count=args.craters, 
        vertical_bands=args.bands, 
        polar_glitch=args.glitch, 
        blur_radius=args.blur
    )
