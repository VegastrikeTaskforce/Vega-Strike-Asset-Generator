#Wie du Varianten herstellst (Beispiele)

#1. Original "Cyber-Metropolis" (Standard - Neon-Cyan, dunkles Asphalt-Grau):

#```bash
#python industrial_world_generator.py --seed 42 --grid-size 15 --density 0.7

#2. "Mars-Kolonie" (Rostrot, Orange Lichter, weniger Grids):

#```bash
#python industrial_world_generator.py --seed 101 --color-land-base "#4a1c11" --color-city-lights "#ff9800" --grid-size 30 --density 0.4

#3. "Ödland" (Wenig Städte, viel Smog, dunkle Grids):

#```bash
#python industrial_world_generator.py --seed 55 --density 0.2 --pollution 0.9 --color-city-lights "#4db6ac"

#4. "Giftgrüne Alien-Megastadt" (Extrem dicht, toxisch):

#```bash
#python industrial_world_generator.py --seed 777 --grid-size 10 --density 0.9 --color-land-polluted "#556b2f" --color-city-lights "#ccff00" --color-ocean-deep "#003300"

#5. "Uranus-Kolonie" (Eisblau, sehr sauber, geometrisch):

#```bash
#python industrial_world_generator.py --seed 123 --color-land-base "#b0bec5" --color-land-polluted "#90a4ae" --color-city-lights "#ffffff" --pollution 0.2

#Technische Besonderheiten dieses Skripts:

#· Domain-Warped Grids: Ein einfaches Schachbrettmuster sähe künstlich aus. Durch die Verschiebung der X- und Y-Koordinaten mittels Rauschen (warp), schlängeln sich die Straßen und Energielinien natürlich um Berge und Täler.
#· Masken-Logik: city_mask bestimmt, wo gebaut wird. grid_lines erzeugt das Muster. land_mask sorgt dafür, dass keine Städte im Ozean schwimmen.
#· Additives Blending: Für das Leuchten der Stadtlichter nutzen wir keine Colormap, sondern addieren die Lichtfarbe direkt auf die gerenderten Pixel (shaded_rgb + (c_city_lights * grid_3d)). Das simuliert echte Emission (Leuchten) im Dunkeln.
#· Smog: Eine weiche, braune Schicht (land_polluted), die über die Kontinente gelegt wird, um den Eindruck einer schweren Industrie-Atmosphäre zu erzeugen.

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LightSource
from scipy.ndimage import gaussian_filter
import argparse

def generate_fractal_noise(width, height, octaves, blur_radius, seed):
    """Generiert nahtloses, fraktales Rauschen."""
    np.random.seed(seed)
    noise = np.zeros((height, width))
    amplitude = 1.0
    for i in range(octaves):
        octave_noise = np.random.rand(height, width)
        smoothed = gaussian_filter(octave_noise, sigma=blur_radius / (i + 1), mode='wrap')
        noise += smoothed * amplitude
        amplitude *= 0.5
    return (noise - np.min(noise)) / (np.max(noise) - np.min(noise))

def generate_industrial_texture(seed, colors, grid_scale, city_density, pollution_level, ice_size, resolution=(1024, 512)):
    """Generiert eine 2:1 stark industrialisierte Planeten-Textur."""
    width, height = resolution
    
    # 1. Basis-Topografie (Land & Wasser)
    terrain = generate_fractal_noise(width, height, octaves=6, blur_radius=10, seed=seed)
    sea_level = 0.5
    land_mask = terrain > sea_level
    
    # 2. Städte-Masken (Wo ist die Industrialisierung am stärksten?)
    # Wir nutzen körniges Rauschen, das nur auf dem Land aktiv ist
    city_noise = generate_fractal_noise(width, height, octaves=4, blur_radius=3, seed=seed + 100)
    city_mask = np.clip((city_noise - (1.0 - city_density)) * 5, 0, 1)
    city_mask = city_mask * land_mask # Nur auf dem Land
    
    # 3. Industrie-Grids (Straßennetze, Energielinien)
    # Koordinaten generieren
    y_indices, x_indices = np.indices((height, width))
    
    # Domain Warping für die Grids (damit sie sich dem Gelände anpassen)
    warp = generate_fractal_noise(width, height, octaves=3, blur_radius=15, seed=seed + 200)
    x_warped = x_indices + (warp * 20)
    y_warped = y_indices + (warp * 20)
    
    # Gitter-Muster erzeugen (Sinuswellen)
    grid_x = np.abs(np.sin(x_warped * np.pi / grid_scale))
    grid_y = np.abs(np.sin(y_warped * np.pi / grid_scale))
    
    # Schwellenwert für die Linien (je kleiner, desto dicker die Linien)
    grid_lines = (grid_x > 0.95) | (grid_y > 0.95)
    grid_lines = grid_lines.astype(float)
    
    # Grid nur auf Land und in Städten anzeigen
    industrial_grid = grid_lines * land_mask * city_mask
    
    # 4. Smog / Verschmutzung (Dunst über dem Land)
    smog = generate_fractal_noise(width, height, octaves=3, blur_radius=40, seed=seed + 300)
    smog = smog * land_mask * pollution_level

    # 5. Farb-Mapping (Der große Mix)
    def hex_to_rgb(hex_str): return mcolors.to_rgb(hex_str)
    
    c_ocean_deep = np.array(hex_to_rgb(colors['ocean_deep']))
    c_ocean_shallow = np.array(hex_to_rgb(colors['ocean_shallow']))
    c_land_base = np.array(hex_to_rgb(colors['land_base']))
    c_land_polluted = np.array(hex_to_rgb(colors['land_polluted']))
    c_city_lights = np.array(hex_to_rgb(colors['city_lights']))
    c_ice = np.array(hex_to_rgb(colors['ice']))

    # Grundfarbe (Wasser & Land)
    rgb_image = np.zeros((height, width, 3))
    
    # Ozeane (Dunkel, ölig)
    rgb_image[~land_mask] = c_ocean_shallow
    rgb_image[terrain < (sea_level - 0.1)] = c_ocean_deep
    
    # Land (Metallisch/Asphalt)
    rgb_image[land_mask] = c_land_base
    
    # Smog auf das Land legen
    smog_3d = smog[:, :, np.newaxis]
    rgb_image = rgb_image * (1 - smog_3d) + c_land_polluted * smog_3d

    # 6. 3D-Relief-Beleuchtung (für die Topografie)
    ls = LightSource(azdeg=315, altdeg=45)
    shaded_rgb = ls.shade_rgb(rgb_image, terrain, vert_exag=2, blend_mode='soft')

    # 7. Die leuchtenden Städte & Grids obendrauf
    # Wir nutzen 'screen' oder 'additive' blending, um das Leuchten zu simulieren
    grid_3d = industrial_grid[:, :, np.newaxis]
    city_glow = city_mask[:, :, np.newaxis]
    
    # Das Grid leuchtet (Emission)
    shaded_rgb = shaded_rgb + (c_city_lights * grid_3d * 0.8)
    
    # Die Städte selbst leuchten etwas schwächer im Hintergrund
    shaded_rgb = shaded_rgb + (c_city_lights * city_glow * 0.2)
    
    # Clipping (Werte dürfen nicht über 1.0 gehen, sonst Fehler beim Plot)
    shaded_rgb = np.clip(shaded_rgb, 0, 1)

    # 8. Polare Eiskappen (verseucht / grau)
    if ice_size > 0:
        y_coords = np.linspace(0, 1, height)[:, np.newaxis]
        ice_mask_top = y_coords < ice_size
        ice_mask_bottom = y_coords > (1.0 - ice_size)
        final_ice_mask = np.clip(ice_mask_top + ice_mask_bottom, 0, 1)[:, :, np.newaxis]
        # Weiche Kante
        final_ice_mask = gaussian_filter(final_ice_mask, sigma=5)
        
        shaded_rgb = shaded_rgb * (1 - final_ice_mask) + c_ice * final_ice_mask

    # 9. Plotten und Speichern
    fig, ax = plt.subplots(figsize=(16, 8), facecolor='#050505')
    ax.imshow(shaded_rgb, interpolation='lanczos')
    ax.axis('off')
    
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.title(f"2:1 Industrial World | Seed: {seed} | Grid: {grid_scale} | Density: {city_density}", 
              color='#00FFCC', loc='right', fontsize=10, alpha=0.8)
    
    filename = f"industrial_world_seed_{seed}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Textur gespeichert als: {filename}")
    
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generiere eine 2:1 industrialisierte Planeten-Textur.")
    
    # Struktur-Parameter
    parser.add_argument('--seed', type=int, default=42, help='Zufalls-Seed für Geografie und Städte')
    parser.add_argument('--grid-size', type=int, default=20, help='Abstand der Industrie-Grids (Kleiner = mehr Linien)')
    parser.add_argument('--density', type=float, default=0.6, help='Dichte der Städte (0.0 bis 1.0)')
    parser.add_argument('--pollution', type=float, default=0.7, help='Stärke des Smogs (0.0 bis 1.0)')
    parser.add_argument('--ice-size', type=float, default=0.08, help='Größe der Polarkappen')

    # Farben (Cyberpunk / Industrial Style)
    parser.add_argument('--color-ocean-deep', type=str, default='#0a1128', help='Tiefsee (Schwarzblau)')
    parser.add_argument('--color-ocean-shallow', type=str, default='#1c2833', help='Küstengewässer (Dunkelgrau/Blau)')
    parser.add_argument('--color-land-base', type=str, default='#2c3e50', help='Land (Asphalt/Anthrazit)')
    parser.add_argument('--color-land-polluted', type=str, default='#5d4037', help='Smog (Dunstbraun)')
    parser.add_argument('--color-city-lights', type=str, default='#00e5ff', help='Stadtlichter/Grids (Neon-Cyan)')
    parser.add_argument('--color-ice', type=str, default='#95a5a6', help='Verschmutztes Eis (Grau)')

    args = parser.parse_args()

    color_config = {
        'ocean_deep': args.color_ocean_deep,
        'ocean_shallow': args.color_ocean_shallow,
        'land_base': args.color_land_base,
        'land_polluted': args.color_land_polluted,
        'city_lights': args.color_city_lights,
        'ice': args.color_ice
    }

    generate_industrial_texture(
        seed=args.seed, 
        colors=color_config, 
        grid_scale=args.grid_size, 
        city_density=args.density, 
        pollution_level=args.pollution,
        ice_size=args.ice_size
    )
