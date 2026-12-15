#Wie du Varianten herstellst (Beispiele)

#1. Original Nachbau (Standard - Venus mit Rissen):

#```bash
#python venus_radar_generator.py --seed 42 --ridges 0.6

#2. Eine "Glatte" Venus (Weniger Tesserae, mehr Ebenen):

#```bash
#python venus_radar_generator.py --seed 88 --ridges 0.1 --craters 500

#3. Ein "Mars" (Rostrot, ohne Tesserae, mehr Krater):

#```bash
#python venus_radar_generator.py --seed 101 --ridges 0.0 --craters 800 --color-dark "#2b0a00" --color-mid "#8b2500" --color-light "#d2691e" --color-highlight "#f4a460"

#4. Ein "Eismond" (Blaue Töne, sehr rau):

#```bash
#python venus_radar_generator.py --seed 55 --ridges 0.8 --color-dark "#001a33" --color-mid "#1a5276" --color-light "#5dade2" --color-highlight "#ffffff"

#5. Ohne Radar-Artefakte (Perfekt für 3D-Engines):

#```bash
#python venus_radar_generator.py --scanlines 0.0 --polar-smear 0.0

#Technische Besonderheiten dieses Skripts:

#· generate_tesserae: Das ist das Herzstück. Um diese netzartigen Risse zu erzeugen, wird Rauschen stark verzerrt (np.roll basierend auf einem anderen Rauschen), dann wird der Sobel-Operator (sobel) angewendet. Dieser findet die Kanten im Rauschen. Diese Kanten werden dann als erhöhte Grate (hell) in die Höhenkarte eingerechnet.
#· scanlines: Simuliert die vertikalen Streifen der Radar-Sensoren, indem zufällige, vertikale Linien leicht aufgehellt werden.
#· polar_smear: Simuliert den unscharfen unteren Rand (Südpol), der bei 2D-Karten oft durch die Projektion verzerrt wird, indem ein anisotroper Gauß-Filter auf die unteren Pixel angewendet wird.
#· blend_mode='overlay': Zusammen mit vert_exag=5 sorgt dies für den extrem harten, kontrastreichen "Relief-Look", der für Radar-Daten typisch ist.

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LightSource
from scipy.ndimage import gaussian_filter, sobel
import argparse

def generate_fractal_noise(width, height, octaves, blur_radius, seed):
    """Generiert nahtloses, fraktales Rauschen."""
    np.random.seed(seed)
    noise = np.zeros((height, width))
    amplitude = 1.0
    for i in range(octaves):
        octave_noise = np.random.rand(height, width)
        # mode='wrap' für nahtlose X-Achse
        smoothed = gaussian_filter(octave_noise, sigma=blur_radius / (i + 1), mode='wrap')
        noise += smoothed * amplitude
        amplitude *= 0.5
    return (noise - np.min(noise)) / (np.max(noise) - np.min(noise))

def add_craters(height, width, num_craters, seed):
    """Fügt zufällige Krater mit nahtlosem X-Wrap hinzu."""
    np.random.seed(seed + 100)
    crater_map = np.zeros((height, width))
    X, Y = np.ogrid[:height, :width]
    
    for _ in range(num_craters):
        cx = np.random.randint(0, width)
        cy = np.random.randint(0, height)
        radius = np.random.randint(2, 10)
        
        dx = np.minimum(np.abs(X - cx), width - np.abs(X - cx))
        dy = np.abs(Y - cy)
        dist = np.sqrt(dx**2 + dy**2)
        
        crater_mask = dist < radius
        rim_mask = (dist >= radius) & (dist < radius * 1.2)
        
        crater_map[crater_mask] -= (1 - dist[crater_mask] / radius) * 0.3
        crater_map[rim_mask] += 0.15
        
    return crater_map

def generate_tesserae(width, height, seed):
    """Generiert das netzartige, zerklüftete Hochland (Tesserae)."""
    # Hochfrequentes Rauschen
    np.random.seed(seed + 200)
    noise = np.random.rand(height, width)
    
    # Starke Verzerrung (Domain Warping)
    warp = generate_fractal_noise(width, height, 3, 2, seed+201)
    warped_noise = np.roll(noise, (warp * 10).astype(int), axis=1)
    warped_noise = np.roll(warped_noise, (warp * 10).astype(int), axis=0)
    
    # Kanten extrahieren (Sobel-Filter)
    dx = sobel(warped_noise, axis=1, mode='wrap')
    dy = sobel(warped_noise, axis=0, mode='wrap')
    edges = np.sqrt(dx**2 + dy**2)
    
    # Thresholding für harte Risse
    edges = (edges > 0.5).astype(float)
    
    # Weichzeichnen, damit es wie erhöhte Grate aussieht
    ridges = gaussian_filter(edges, sigma=1.5, mode='wrap')
    return (ridges - np.min(ridges)) / (np.max(ridges) - np.min(ridges))

def generate_venus_radar(seed, colors, crater_count, ridge_strength, scanlines, polar_smear, resolution=(1024, 512)):
    """Generiert eine Venus-ähnliche Radar-Textur."""
    width, height = resolution
    
    # 1. Grundgelände (rau)
    base_terrain = generate_fractal_noise(width, height, octaves=6, blur_radius=3, seed=seed)
    
    # 2. Großflächige Hochländer (z.B. Ishtar Terra)
    highlands = generate_fractal_noise(width, height, octaves=2, blur_radius=30, seed=seed+50)
    # Kontrast erhöhen für klare Abgrenzung
    highlands = 1 / (1 + np.exp(-(highlands - 0.6) * 10))
    
    # 3. Tesserae (Risse & Grate)
    tesserae = generate_tesserae(width, height, seed=seed) * ridge_strength
    
    # 4. Krater
    craters = add_craters(height, width, num_craters=crater_count, seed=seed)
    
    # 5. Höhenkarte kombinieren
    elevation = base_terrain + highlands + tesserae + craters
    elevation = (elevation - np.min(elevation)) / (np.max(elevation) - np.min(elevation))

    # 6. Farb-Mapping (Venus-Palette)
    def hex_to_rgb(hex_str): return mcolors.to_rgb(hex_str)
    
    color_points = [
        (0.0, hex_to_rgb(colors['dark'])),     # Tiefe Ebenen (Dunkelbraun)
        (0.4, hex_to_rgb(colors['mid'])),      # Mittlere Ebenen (Rost)
        (0.7, hex_to_rgb(colors['light'])),    # Hochländer (Orange)
        (1.0, hex_to_rgb(colors['highlight'])) # Tesserae/Gipfel (Weiß)
    ]
    cmap = mcolors.LinearSegmentedColormap.from_list("venus_radar", color_points)

    # 7. 3D-Beleuchtung
    ls = LightSource(azdeg=315, altdeg=45)
    rgb_image = cmap(elevation)
    # Starker Relief-Effekt (vert_exag=5)
    shaded_rgb = ls.shade_rgb(rgb_image, elevation, vert_exag=5, blend_mode='overlay')

    # 8. Radar-Scanlines (Vertikale Artefakte)
    if scanlines > 0:
        np.random.seed(seed + 999)
        for _ in range(int(width * scanlines)):
            x = np.random.randint(0, width)
            # Füge eine feine, leicht transparente Linie hinzu
            shaded_rgb[:, x, :] = shaded_rgb[:, x, :] * 0.85 + 0.15 # Leicht aufhellen

    # 9. Polar-Smear (Verschmierung am unteren Rand wie im Original)
    if polar_smear > 0:
        smear_pixels = int(height * polar_smear)
        bottom_slice = shaded_rgb[-smear_pixels:, :, :]
        bottom_blurred = np.zeros_like(bottom_slice)
        for c in range(3):
            bottom_blurred[:, :, c] = gaussian_filter(bottom_slice[:, :, c], sigma=(smear_pixels/2, smear_pixels*3), mode='wrap')
        shaded_rgb[-smear_pixels:, :, :] = bottom_blurred

    # 10. Plotten und Speichern
    fig, ax = plt.subplots(figsize=(16, 8), facecolor='black')
    ax.imshow(shaded_rgb, interpolation='lanczos')
    ax.axis('off')
    
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.title(f"2:1 Venus Radar Texture | Seed: {seed}", color='white', loc='right', fontsize=10, alpha=0.7)
    
    filename = f"venus_radar_seed_{seed}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Textur gespeichert als: {filename}")
    
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generiere eine 2:1 Venus-Radar-Textur.")
    
    parser.add_argument('--seed', type=int, default=42, help='Zufalls-Seed')
    parser.add_argument('--craters', type=int, default=300, help='Anzahl der Krater')
    parser.add_argument('--ridges', type=float, default=0.5, help='Stärke der Tesserae (Risse/Grate)')
    parser.add_argument('--scanlines', type=float, default=0.05, help='Dichte der Radar-Scanlines (0.0 = aus)')
    parser.add_argument('--polar-smear', type=float, default=0.05, help='Verschmierung am unteren Rand')
    
    # Farben (Standardwerte passend zum Venus-Bild)
    parser.add_argument('--color-dark', type=str, default='#3b1a05', help='Dunkle Ebenen')
    parser.add_argument('--color-mid', type=str, default='#a33e0b', help='Mittlere Ebenen (Rost)')
    parser.add_argument('--color-light', type=str, default='#d97715', help='Hochländer (Orange)')
    parser.add_argument('--color-highlight', type=str, default='#ffffff', help='Tesserae/Gipfel (Weiß)')

    args = parser.parse_args()

    color_config = {
        'dark': args.color_dark,
        'mid': args.color_mid,
        'light': args.color_light,
        'highlight': args.color_highlight
    }

    generate_venus_radar(
        seed=args.seed, 
        colors=color_config, 
        crater_count=args.craters, 
        ridge_strength=args.ridges, 
        scanlines=args.scanlines,
        polar_smear=args.polar_smear
    )
