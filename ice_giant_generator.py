#Wie du Varianten herstellst (Beispiele)

#1. Original Nachbau (Standard - Neptun-Style):

#```bash
#python ice_giant_generator.py --seed 42 --turbulence 0.18 --bands 10

#2. Ein "Uranus" (Ruhiger, heller, weniger Bänder):

#```bash
#python ice_giant_generator.py --seed 88 --turbulence 0.05 --bands 4 --color-deep "#5fb4c4" --color-mid "#a1e2ea" --color-light "#cbf7fb" --color-highlight "#ffffff"

#3. Ein "Toxic Gas Giant" (Giftgrün/Gelb, extrem chaotisch):

#```bash
#python ice_giant_generator.py --seed 101 --turbulence 0.25 --bands 12 --color-deep "#1a3311" --color-mid "#4d7c1b" --color-light "#a3e635" --color-highlight "#fef08a"

#4. Ein "Blutmond" / Lava-Atmosphäre (Rot/Schwarz, sehr starker Kontrast):

#```bash
#python ice_giant_generator.py --seed 777 --turbulence 0.20 --bands 15 --color-deep "#1a0000" --color-mid "#7f1d1d" --color-light "#ef4444" --color-highlight "#fca5a5"

#Technische Besonderheiten dieses Skripts:

#· Die turbulence_mask: Das ist der Trick, warum das Bild in der Mitte so chaotisch ist und oben/unten ruhig. Ein Gauß-Filter wird über die Y-Achse gelegt und fungiert als "Verstärker" für das Domain Warping in der Äquatorregion.
#· Die Sigmoid-Kurve: (1 / (1 + np.exp(...))). Normales Rauschen sieht immer ein bisschen "matschig" aus. Die Sigmoid-Funktion zwingt die Werte in Extreme, wodurch diese scharfen, wulstigen Ränder entstehen, die wie Flüssigkeitstropfen aussehen.
#· blend_mode='overlay': Dies sorgt dafür, dass die Beleuchtung die Farben nicht auswäscht, sondern die Kontraste (die tiefen Blautöne und die hellen Cyan-Spitzen) verstärkt werden.

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LightSource
from scipy.ndimage import gaussian_filter
import argparse

def generate_fractal_noise(width, height, octaves, blur_radius, seed, stretch_y=1):
    """Generiert nahtloses, fraktales Rauschen (optional auf Y gestreckt)."""
    np.random.seed(seed)
    noise = np.zeros((height, width))
    amplitude = 1.0
    
    for i in range(octaves):
        # Y-Streckung für Bänder-Effekt
        h_stretched = max(1, int(height / stretch_y))
        octave_noise = np.random.rand(h_stretched, width)
        
        # Auf ursprüngliche Höhe skalieren
        from scipy.ndimage import zoom
        octave_noise = zoom(octave_noise, (height / h_stretched, 1), order=1)
        
        smoothed = gaussian_filter(octave_noise, sigma=blur_radius / (i + 1), mode='wrap')
        noise += smoothed * amplitude
        amplitude *= 0.5
        
    return (noise - np.min(noise)) / (np.max(noise) - np.min(noise))

def generate_ice_giant_texture(seed, colors, turbulence, band_freq, blur_radius=4, resolution=(1024, 512)):
    """
    Generiert eine 2:1 Equirectangular Eisriesen-Textur mit turbulentem Äquator.
    """
    width, height = resolution
    
    # 1. Basis-Bänder erzeugen (horizontal, glatt)
    bands = generate_fractal_noise(width, height, octaves=3, blur_radius=blur_radius*2, seed=seed, stretch_y=band_freq)
    
    # 2. Turbulenz-Maske (Am Äquator stark, an den Polen schwach)
    y_norm = np.linspace(-1, 1, height)[:, np.newaxis]
    # Gauss-Kurve für die Mitte
    turbulence_mask = np.exp(-(y_norm**2) / (2 * 0.15**2)) 
    
    # 3. Verwirbelungs-Rauschen (Domain Warping)
    warp_x = generate_fractal_noise(width, height, octaves=4, blur_radius=2, seed=seed + 1)
    warp_y = generate_fractal_noise(width, height, octaves=4, blur_radius=2, seed=seed + 2)
    
    # Verschiebung berechnen (skaliert durch Turbulenz-Stärke und Maske)
    shift_x = (warp_x - 0.5) * turbulence * turbulence_mask
    shift_y = (warp_y - 0.5) * turbulence * turbulence_mask
    
    # Koordinaten-Gitter
    y_indices, x_indices = np.indices((height, width))
    
    # Koordinaten verschieben (X wrappt nahtlos)
    x_warped = (x_indices + (shift_x * width)).astype(int) % width
    y_warped = np.clip(y_indices + (shift_y * height), 0, height - 1).astype(int)
    
    # 4. Verzerrte Textur abrufen
    warped_texture = bands[y_warped, x_warped]
    
    # 5. Kontrast erhöhen, um die "klebrigen" Ränder zu erzeugen
    # Eine steile Sigmoid-Funktion presst die Werte an die Extreme (0 und 1)
    contrast = 8.0
    warped_texture = 1 / (1 + np.exp(-(warped_texture - 0.5) * contrast))

    # 6. Farb-Mapping
    def hex_to_rgb(hex_str): return mcolors.to_rgb(hex_str)
    
    color_points = [
        (0.0, hex_to_rgb(colors['deep'])),
        (0.3, hex_to_rgb(colors['mid'])),
        (0.7, hex_to_rgb(colors['light'])),
        (1.0, hex_to_rgb(colors['highlight']))
    ]
    cmap = mcolors.LinearSegmentedColormap.from_list("ice_giant", color_points)

    # 7. 3D-Relief-Beleuchtung
    ls = LightSource(azdeg=315, altdeg=45)
    rgb_image = cmap(warped_texture)
    # Vert_exag erzeugt den starken Glanz auf den Wellen
    shaded_rgb = ls.shade_rgb(rgb_image, warped_texture, vert_exag=4, blend_mode='overlay')

    # 8. Plotten und Speichern
    fig, ax = plt.subplots(figsize=(16, 8), facecolor='#0a0a0a')
    ax.imshow(shaded_rgb, interpolation='lanczos')
    ax.axis('off')
    
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.title(f"2:1 Ice Giant Texture | Seed: {seed} | Turbulence: {turbulence}", 
              color='white', loc='right', fontsize=10, alpha=0.7)
    
    filename = f"ice_giant_seed_{seed}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Textur gespeichert als: {filename}")
    
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generiere eine 2:1 Eisriesen-Textur.")
    
    # Kern-Parameter (wie in den vorherigen Skripten)
    parser.add_argument('--seed', type=int, default=42, help='Zufalls-Seed für Muster')
    parser.add_argument('--turbulence', type=float, default=0.15, help='Stärke der Verwirbelung (Standard: 0.15)')
    parser.add_argument('--bands', type=float, default=8.0, help='Häufigkeit der horizontalen Bänder')
    parser.add_argument('--blur', type=int, default=3, help='Weichzeichnung der Details')
    
    # Farben (Standardwerte entsprechen dem Referenzbild)
    parser.add_argument('--color-deep', type=str, default='#1a3b5c', help='Tiefes Blau (Hintergrund)')
    parser.add_argument('--color-mid', type=str, default='#3e7a9e', help='Mittleres Blau (Hauptfarbe)')
    parser.add_argument('--color-light', type=str, default='#66b2d6', help='Helles Blau (Akzente)')
    parser.add_argument('--color-highlight', type=str, default='#d4f1f9', help='Fast Weiß (Glanzlichter)')

    args = parser.parse_args()

    color_config = {
        'deep': args.color_deep,
        'mid': args.color_mid,
        'light': args.color_light,
        'highlight': args.color_highlight
    }

    generate_ice_giant_texture(
        seed=args.seed, 
        colors=color_config, 
        turbulence=args.turbulence, 
        band_freq=args.bands, 
        blur_radius=args.blur
    )
