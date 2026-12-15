#Wie du Varianten herstellst (Beispiele)

#1. Original Mars-Nachbau (Standard):

#```bash
#python mars_like_generator.py --seed 42 --craters 500 --dark-spots 50 --ice-cap 0.08 --glitch-top

#2. Eine trockene, rote Wüstenwelt (ohne Polareis, mehr Krater):

#```bash
#python mars_like_generator.py --seed 101 --craters 1000 --dark-spots 20 --ice-cap 0.0 --color-base "#A52A2A"

#3. Ein "Titan"-ähnlicher Mond (Orange/Gelb, weniger dunkle Flecken):

#```bash
#python mars_like_generator.py --seed 55 --craters 100 --dark-spots 15 --color-base "#DAA520" --color-dark "#8B6508" --color-ice "#FFD700" --ice-cap 0.05

#4. Eine exotische Alien-Wüste (Lila und Türkis):

#```bash
#python mars_like_generator.py --seed 999 --craters 300 --color-base "#8B008B" --color-dark "#00008B" --color-ice "#E0FFFF" --glitch-top

#Was diesen Code besonders macht:

#1. Albedo-Masken: Die dunklen Flecken #sind keine Krater, sondern großflächige #Farbvariationen (Albedo). Das Skript #nutzt ein weiches, tiefpassgefiltertes #Rauschen, um diese organischen #Flecken zu erzeugen, die typisch für #Marskarten sind.
#2. Overlay-Beleuchtung: Statt soft wird #hier overlay als Blend-Modus für die #Schatten genutzt. Das sorgt dafür, dass #die Rost-Farben kräftig bleiben, aber die #Krater trotzdem tiefe, dunkle Schatten #werfen.
#3. Der "Glitch": Wenn du --glitch-top #setzt, wird der obere Rand der Eiskappe #mit horizontalem Rauschen verzerrt, #was exakt den "verschmierten" Look #deines Referenzbildes nachahmt.
#4. Nahtlosigkeit: Trotz der vielen Krater #und der Verzerrung am Pol ist die #X-Achse (Links/Rechts) perfekt nahtlos #für 3D-Software wie Blender.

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

def add_craters(height, width, num_craters, min_radius, max_radius, seed):
    """Fügt zufällige Krater mit nahtlosem X-Wrap hinzu."""
    np.random.seed(seed + 100)
    crater_map = np.zeros((height, width))
    X, Y = np.ogrid[:height, :width]
    
    for _ in range(num_craters):
        cx = np.random.randint(0, width)
        cy = np.random.randint(0, height)
        radius = np.random.randint(min_radius, max_radius)
        
        # X-Wrap für nahtlose Textur
        dx = np.minimum(np.abs(X - cx), width - np.abs(X - cx))
        dy = np.abs(Y - cy)
        dist = np.sqrt(dx**2 + dy**2)
        
        # Kraterprofil: innen tief (dunkel), außen Wall (hell)
        crater_mask = dist < radius
        rim_mask = (dist >= radius) & (dist < radius * 1.3)
        
        depth = np.random.uniform(0.1, 0.3) # Unterschiedliche Tiefen
        crater_map[crater_mask] -= (1 - dist[crater_mask] / radius) * depth
        crater_map[rim_mask] += (depth * 0.5)
        
    return crater_map

def generate_mars_texture(seed, colors, crater_count, dark_spots_scale, ice_size, glitch_top, resolution=(1024, 512)):
    """Generiert eine Mars-ähnliche 2:1 Textur."""
    width, height = resolution
    
    # 1. Grundgelände (rau und detailliert)
    base_terrain = generate_fractal_noise(width, height, octaves=6, blur_radius=4, seed=seed)
    
    # 2. Krater hinzufügen (viele kleine, einige große)
    craters = add_craters(height, width, num_craters=crater_count, min_radius=1, max_radius=8, seed=seed)
    
    # Kombiniere Gelände und Krater für die Höhenkarte (Elevation)
    elevation = base_terrain + craters
    elevation = (elevation - np.min(elevation)) / (np.max(elevation) - np.min(elevation))

    # 3. Dunkle Albedo-Flecken generieren (Domain Warping)
    # Wir erzeugen ein weiches, großflächiges Rauschen
    albedo_noise = generate_fractal_noise(width, height, octaves=2, blur_radius=dark_spots_scale, seed=seed + 500)
    # Schwellenwert bestimmt, wie viel von der Oberfläche dunkel ist
    albedo_mask = gaussian_filter(albedo_noise, sigma=dark_spots_scale/2, mode='wrap')
    # Normalisieren auf 0-1
    albedo_mask = (albedo_mask - np.min(albedo_mask)) / (np.max(albedo_mask) - np.min(albedo_mask))
    # Wir nutzen eine Sigmoid-Funktion, um harte Kanten weich zu machen
    albedo_mask = 1 / (1 + np.exp(-(albedo_mask - 0.55) * 15))

    # 4. Farb-Mapping
    def hex_to_rgb(hex_str): return mcolors.to_rgb(hex_str)
    
    # Farben
    c_base = np.array(hex_to_rgb(colors['base']))
    c_dark = np.array(hex_to_rgb(colors['dark']))
    c_ice = np.array(hex_to_rgb(colors['ice']))
    
    # Erstelle ein leeres RGB-Bild
    rgb_image = np.zeros((height, width, 3))
    
    # Mische Basis- und dunkle Farbe basierend auf der Albedo-Maske
    # shape: (H, W, 1) für Broadcasting
    mask_3d = albedo_mask[:, :, np.newaxis] 
    rgb_image = c_base * (1 - mask_3d) + c_dark * mask_3d

    # 5. 3D-Relief-Beleuchtung anwenden
    ls = LightSource(azdeg=315, altdeg=45)
    # Wir nutzen die Elevation für den Schattenwurf
    # 'overlay' oder 'soft' mischt Schatten mit den Farben
    shaded_rgb = ls.shade_rgb(rgb_image, elevation, vert_exag=3, blend_mode='overlay')

    # 6. Polare Eiskappen
    if ice_size > 0:
        y_coords = np.linspace(0, 1, height)[:, np.newaxis]
        
        # Oben (mit optionalem Glitch/Verzerrung)
        top_ice_limit = ice_size
        if glitch_top:
            # Füge horizontales Rauschen hinzu, um den "verschmierten" Rand zu simulieren
            glitch_noise = np.random.rand(width) * 0.05
            glitch_noise = gaussian_filter(glitch_noise, sigma=5)
            ice_mask_top = y_coords < (top_ice_limit + glitch_noise)
        else:
            # Weicher Übergang
            ice_mask_top = y_coords < top_ice_limit
            ice_mask_top = gaussian_filter(ice_mask_top.astype(float), sigma=2)
            
        # Unten
        ice_mask_bottom = y_coords > (1.0 - ice_size)
        ice_mask_bottom = gaussian_filter(ice_mask_bottom.astype(float), sigma=2)
        
        # Kombinierte Eismaske
        final_ice_mask = np.clip(ice_mask_top + ice_mask_bottom, 0, 1)[:, :, np.newaxis]
        
        # Eis über das Bild legen
        shaded_rgb = shaded_rgb * (1 - final_ice_mask) + c_ice * final_ice_mask

    # 7. Plotten und Speichern
    fig, ax = plt.subplots(figsize=(16, 8), facecolor='black')
    ax.imshow(shaded_rgb, interpolation='lanczos')
    ax.axis('off')
    
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.title(f"2:1 Mars-like Texture | Seed: {seed}", color='white', loc='right', fontsize=10, alpha=0.7)
    
    filename = f"mars_like_seed_{seed}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Textur gespeichert als: {filename}")
    
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generiere eine 2:1 Mars-ähnliche Planeten-Textur.")
    
    # Kern-Parameter (wie in den vorherigen Skripten)
    parser.add_argument('--seed', type=int, default=42, help='Zufalls-Seed für Gelände und Flecken')
    parser.add_argument('--craters', type=int, default=400, help='Anzahl der Krater')
    parser.add_argument('--dark-spots', type=int, default=40, help='Größe/Skalierung der dunklen Albedo-Flecken (höher = größer)')
    parser.add_argument('--ice-cap', type=float, default=0.08, help='Größe der Polarkappen (0.0 bis 0.2)')
    parser.add_argument('--glitch-top', action='store_true', help='Verzerrter, verschmierter Rand am Nordpol')
    
    # Farben (Standardwerte passend zum Mars-Referenzbild)
    parser.add_argument('--color-base', type=str, default='#c46a2f', help='Grundfarbe (Rost-Orange)')
    parser.add_argument('--color-dark', type=str, default='#3b2e30', help='Dunkle Albedo (Dunkelgrau/Purpur)')
    parser.add_argument('--color-ice', type=str, default='#f4e8dc', help='Farbe der Polarkappen (Eis/Creme)')

    args = parser.parse_args()

    color_config = {
        'base': args.color_base,
        'dark': args.color_dark,
        'ice': args.color_ice
    }

    generate_mars_texture(
        seed=args.seed, 
        colors=color_config, 
        crater_count=args.craters, 
        dark_spots_scale=args.dark_spots, 
        ice_size=args.ice_cap,
        glitch_top=args.glitch_top
    )
