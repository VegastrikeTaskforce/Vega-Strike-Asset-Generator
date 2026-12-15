#Beispiele für Earth-like Alien Worlds

#1. Eine Welt mit mehr Ozeanen (Wasserwelt):

#``bash
#python planet_texture_generator.py --seed 88 --sea-level 0.65 --ice-cap 0.2

#2. Eine Wüstenwelt (z.B. Arrakis):

#```bash
#python planet_texture_generator.py --seed 12 --sea-level 0.3 --coast "#C1440E" --desert "#E67E22" --ocean-shallow "#5D4037"

#3. Eine Welt mit riesigen Polareis-Kappen (Eiszeit):

#```bash
#python planet_texture_generator.py --seed 55 --ice-cap 0.35 --coast "#A9CCE3" --desert "#D6EAF8"

#4. Eine Alien-Welt (Lila/Neon):

#```bash
#python planet_texture_generator.py --seed 777 --ocean-deep "#2B0B3F" --coast "#39FF14" --desert "#FF00FF" --mountain "#8A2BE2"

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LightSource
from scipy.ndimage import gaussian_filter
import argparse

def generate_planet_texture(seed, colors, blur_radius=10, sea_level=0.5, ice_cap_size=0.15, resolution=(1024, 512)):
    """
    Generiert eine nahtlose 2:1 Equirectangular Planeten-Textur.
    """
    np.random.seed(seed)
    width, height = resolution
    
    # 1. Fraktales Rauschen (Fractal Noise) für realistische Geografie
    # Wir summieren mehrere Ebenen von Rauschen (Octaves)
    terrain = np.zeros((height, width))
    amplitude = 1.0
    frequency = 4
    
    for i in range(4): # 4 Ebenen für Details
        noise = np.random.rand(height, width)
        # mode='wrap' sorgt dafür, dass Links und Rechts nahtlos zusammenpassen!
        smoothed = gaussian_filter(noise, sigma=blur_radius / (i+1), mode='wrap')
        terrain += smoothed * amplitude
        amplitude *= 0.5
        frequency *= 2

    # Normalisieren auf 0 bis 1
    terrain = (terrain - np.min(terrain)) / (np.max(terrain) - np.min(terrain))

    # 2. Klima-Maske (Pole vereisen, Äquator heiß)
    # Erstelle ein Koordinatensystem von -90 bis 90 (Breitengrad)
    y_coords = np.linspace(-90, 90, height)
    # Temperatur: 1 am Äquator, 0 an den Polen
    temperature = np.cos(np.radians(y_coords))[:, np.newaxis] 
    temperature = np.repeat(temperature, width, axis=1)

    # 3. Höhen und Ozeane formen
    # Verschiebe das Terrain basierend auf dem Sea-Level
    # Tiefen < sea_level sind Ozean, Höhen > sea_level sind Land
    elevation = terrain - sea_level
    
    # 4. Farb-Mapping (Colormap) mit Klimaeinfluss
    # Wir erstellen eine 2D-Farbkarte
    rgb_image = np.zeros((height, width, 3))
    
    # Farben konvertieren (Hex zu RGB)
    def hex_to_rgb(hex_str): return mcolors.to_rgb(hex_str)
    c_ocean_deep = hex_to_rgb(colors['ocean_deep'])
    c_ocean_shallow = hex_to_rgb(colors['ocean_shallow'])
    c_coast = hex_to_rgb(colors['coast'])
    c_desert = hex_to_rgb(colors['desert'])
    c_mountain = hex_to_rgb(colors['mountain'])
    c_snow = hex_to_rgb(colors['snow'])

    # Zuweisung der Farben basierend auf Höhe (elevation)
    # Ozeane
    ocean_mask = elevation < 0
    rgb_image[ocean_mask] = c_ocean_shallow
    rgb_image[elevation < -0.15] = c_ocean_deep

    # Land
    land_mask = elevation >= 0
    rgb_image[land_mask] = c_coast
    
    # Wüsten (Tiefland, aber nicht zu nah am Wasser)
    rgb_image[(elevation > 0.05) & (elevation < 0.15)] = c_desert
    
    # Gebirge
    rgb_image[elevation > 0.15] = c_mountain

    # 5. Polar-Eis (Schnee) basierend auf Temperatur und Eis-Zonengröße
    # Wenn die Temperatur unter einem bestimmten Wert ist, wird es weiß
    ice_threshold = 1.0 - ice_cap_size
    ice_mask = (temperature < ice_threshold) & (elevation > -0.1) # Nur auf Land und flachem Wasser
    rgb_image[ice_mask] = c_snow

    # 6. 3D-Relief-Schatten (Bump Mapping)
    # Erzeugt den realistischen "eingravierten" Look deines Beispielbildes
    ls = LightSource(azdeg=315, altdeg=45)
    
    # Nur die Höhendaten für den Schatten verwenden
    shaded_rgb = ls.shade_rgb(rgb_image, elevation, vert_exag=5, blend_mode='soft')

    # 7. Plotten (Exakt 2:1 Format)
    fig, ax = plt.subplots(figsize=(16, 8), facecolor='#0a0a0a')
    ax.imshow(shaded_rgb, interpolation='lanczos') # 'lanczos' glättet die Textur
    ax.axis('off')
    
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0) # Keine Ränder
    plt.title(f"2:1 Equirectangular Planet Texture | Seed: {seed} | Sea Level: {sea_level}", 
              color='white', loc='right', fontsize=10, alpha=0.7)
    
    # Speichern als Bilddatei für 3D-Engines
    filename = f"planet_texture_seed_{seed}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Textur gespeichert als: {filename}")
    
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generiere eine 2:1 Equirectangular Planeten-Textur.")
    
    parser.add_argument('--seed', type=int, default=42, help='Zufalls-Seed für die Kontinente')
    parser.add_argument('--blur', type=int, default=12, help='Weichzeichnung der Konturen')
    parser.add_argument('--sea-level', type=float, default=0.5, help='Wasserstand (0.3 = viel Wasser, 0.7 = viel Land)')
    parser.add_argument('--ice-cap', type=float, default=0.15, help='Größe der Polarkappen (0.0 = kein Eis, 0.3 = große Kappen)')
    
    # Farben
    parser.add_argument('--ocean-deep', type=str, default='#0A1C3A')
    parser.add_argument('--ocean-shallow', type=str, default='#2E75B6')
    parser.add_argument('--coast', type=str, default='#4CAF50')
    parser.add_argument('--desert', type=str, default='#D2B48C')
    parser.add_argument('--mountain', type=str, default='#8B4513')
    parser.add_argument('--snow', type=str, default='#FFFFFF')

    args = parser.parse_args()

    color_config = {
        'ocean_deep': args.ocean_deep,
        'ocean_shallow': args.ocean_shallow,
        'coast': args.coast,
        'desert': args.desert,
        'mountain': args.mountain,
        'snow': args.snow
    }

    generate_planet_texture(args.seed, color_config, blur_radius=args.blur, 
                            sea_level=args.sea_level, ice_cap_size=args.ice_cap)
