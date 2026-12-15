#Wie du Varianten herstellst (Beispiele)

#1. Original Nachbau (Standard - Fast einfarbiges Orange):

#```bash
#python venus_like_generator.py

#2. Eine "Venus" mit mehr sichtbaren Wolkenstrukturen:
#Erhöht die Intensität der Wolken (--clouds 0.4).

#```bash
#python venus_like_generator.py --seed 99 --clouds 0.4

#3. Ein "Neptun" (Blauer Farbverlauf, ruhige Atmosphäre):

#```bash
#python venus_like_generator.py --seed 55 --color-dark "#1B4F72" --color-mid "#2E86C1" --color-light "#85C1E9" --clouds 0.1

#4. Ein "Mars" (Rostrot, weniger Verlauf, mehr Struktur):

#```bash
#python venus_like_generator.py --seed 123 --color-dark "#922B21" --color-mid "#C0392B" --color-light "#E74C3C" --gradient 0.3 --clouds 0.3

#5. Eine "Alien-Säurewelt" (Giftgrün/Gelb):

#```bash
#python venus_like_generator.py --seed 777 --color-dark "#556B2F" --color-mid "#9ACD32" --color-light "#FFFF00"

#Technische Besonderheiten dieses Skripts:

#· zoom für Y-Streckung: Um die weichen, horizontalen/diagonalen Schlieren zu erzeugen, wird das Rauschen auf der Y-Achse "gestaucht" (weniger Pixel) und dann wieder auf die volle Höhe vergrößert. Das erzeugt diese typischen, in die Länge gezogenen Wolkenbänder.
#· Sehr starker Blur (blur_radius=40): Normales Rauschen ist zu "körnig". Ein massiver Gauß-Filter glättet es zu einer milchigen, wolkigen Masse.
#· Zwei Ebenen: Durch das Überlagern von zwei Rausch-Ebenen mit unterschiedlicher Streckung (stretch_y=5 und stretch_y=8) und einer horizontalen Verschiebung (np.roll) entsteht ein natürlicher, nicht wiederholender Look.
#· Subtilere Beleuchtung (vert_exag=1.0): Im Gegensatz zu den vorherigen Skripten (wo vert_exag=4 genutzt wurde), wird hier kaum Höhe simuliert. Das Bild bleibt flach und texturlos, genau wie im Original.

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from scipy.ndimage import gaussian_filter
import argparse

def generate_smooth_noise(width, height, blur_radius, stretch_y, seed):
    """Generiert extrem weiches, nahtloses Rauschen."""
    np.random.seed(seed)
    # Einfaches Rauschen
    noise = np.random.rand(height, width)
    
    # Auf Y-Achse stauchen, um horizontale/diagonale Schlieren zu erzeugen
    from scipy.ndimage import zoom
    h_stretched = max(1, int(height / stretch_y))
    noise_stretched = zoom(noise, (h_stretched / height, 1), order=1)
    noise_stretched = zoom(noise_stretched, (height / h_stretched, 1), order=1)
    
    # Sehr stark weichzeichnen (weiche Wolken)
    # mode='wrap' für nahtlose X-Achse
    smoothed = gaussian_filter(noise_stretched, sigma=blur_radius, mode='wrap')
    
    return (smoothed - np.min(smoothed)) / (np.max(smoothed) - np.min(smoothed))

def generate_venus_texture(seed, colors, cloud_intensity, gradient_strength, resolution=(1024, 512)):
    """Generiert eine homogene Atmosphären-Textur (Venus-Style)."""
    width, height = resolution
    
    # 1. Vertikaler Basis-Farbverlauf (Gradient)
    # y_coords von 0 bis 1
    y_coords = np.linspace(0, 1, height)[:, np.newaxis]
    # Gradient: Oben dunkler, unten heller
    gradient = y_coords * gradient_strength
    
    # 2. Weiche Wolken/Schlieren erzeugen
    # Wir nutzen mehrere Ebenen von weichem Rauschen für organische Formen
    cloud_layer1 = generate_smooth_noise(width, height, blur_radius=40, stretch_y=5, seed=seed)
    cloud_layer2 = generate_smooth_noise(width, height, blur_radius=20, stretch_y=8, seed=seed + 1)
    
    # Kombinieren (mit Wrap-around für X)
    # Wir verschieben die Wolken leicht, um diagonale Muster zu erhalten
    shift = int(width * 0.15)
    cloud_layer2 = np.roll(cloud_layer2, shift, axis=1)
    
    clouds = (cloud_layer1 * 0.7 + cloud_layer2 * 0.3)
    
    # Kontrast der Wolken leicht erhöhen
    clouds = 1 / (1 + np.exp(-(clouds - 0.5) * 5))
    
    # 3. Textur kombinieren
    # Der Verlauf dominiert, die Wolken sind nur subtil
    texture = gradient + (clouds - 0.5) * cloud_intensity
    
    # Normalisieren auf 0-1
    texture = (texture - np.min(texture)) / (np.max(texture) - np.min(texture))

    # 4. Farb-Mapping
    def hex_to_rgb(hex_str): return mcolors.to_rgb(hex_str)
    
    # Colormap (Dunkles Rot-Orange zu hellem Gelb-Orange)
    color_points = [
        (0.0, hex_to_rgb(colors['dark'])),     # Oben (Dunkel)
        (0.5, hex_to_rgb(colors['mid'])),      # Mitte
        (1.0, hex_to_rgb(colors['light']))     # Unten (Hell)
    ]
    cmap = mcolors.LinearSegmentedColormap.from_list("venus_atmosphere", color_points)

    # 5. Farben anwenden
    rgb_image = cmap(texture)
    
    # Optional: Eine extrem subtile Beleuchtung, um die Schlieren plastischer zu machen
    # Wir nutzen die Cloud-Daten für einen minimalen 3D-Effekt
    from matplotlib.colors import LightSource
    ls = LightSource(azdeg=315, altdeg=45)
    # vert_exag=0.5 (sehr flach), blend_mode='soft'
    shaded_rgb = ls.shade_rgb(rgb_image, clouds, vert_exag=1.0, blend_mode='soft')

    # 6. Plotten und Speichern
    fig, ax = plt.subplots(figsize=(16, 8), facecolor='#0a0a0a')
    ax.imshow(shaded_rgb, interpolation='lanczos')
    ax.axis('off')
    
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.title(f"2:1 Venus-like Atmosphere | Seed: {seed} | Clouds: {cloud_intensity}", 
              color='white', loc='right', fontsize=10, alpha=0.7)
    
    filename = f"venus_texture_seed_{seed}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Textur gespeichert als: {filename}")
    
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generiere eine 2:1 homogene Atmosphären-Textur.")
    
    # Parameter
    parser.add_argument('--seed', type=int, default=42, help='Zufalls-Seed für Wolkenmuster')
    parser.add_argument('--clouds', type=float, default=0.15, help='Intensität der Wolkenschlieren (0.0 = keine, 0.5 = stark)')
    parser.add_argument('--gradient', type=float, default=0.6, help='Stärke des vertikalen Farbverlaufs')
    
    # Farben (Standardwerte entsprechen dem Bild)
    parser.add_argument('--color-dark', type=str, default='#D35400', help='Oben (Dunkles Orange)')
    parser.add_argument('--color-mid', type=str, default='#E67E22', help='Mitte (Kräftiges Orange)')
    parser.add_argument('--color-light', type=str, default='#F39C12', help='Unten (Helles Orange/Gelb)')

    args = parser.parse_args()

    color_config = {
        'dark': args.color_dark,
        'mid': args.color_mid,
        'light': args.color_light
    }

    generate_venus_texture(
        seed=args.seed, 
        colors=color_config, 
        cloud_intensity=args.clouds, 
        gradient_strength=args.gradient
    )
