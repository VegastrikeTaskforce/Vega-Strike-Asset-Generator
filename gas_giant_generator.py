#Wie du Varianten herstellst (Beispiele)

#1. Standard-Welt (ähnlich deinem Bild):

#```bash
#python gas_giant_generator.py --seed 42 --warp 25 --bands 20

#2. Ein "Jupiter" (Mehr Bänder, stärkere Farbkontraste, mehr Verwirbelung):

#`bash
#python gas_giant_generator.py --seed 101 --warp 40 --bands 30 --dark "#8B4513" --mid "#D2691E" --light "#F5DEB3" --accent "#FFDEAD" --highlight "#FFFFFF"

#3. Ein "Neptun" (Blaue Töne, weniger Bänder, ruhiger):

#```bash
#python gas_giant_generator.py --seed 77 --warp 15 --bands 10 --dark "#000080" --mid "#4169E1" --light "#87CEEB" --accent "#00BFFF" --highlight "#E0FFFF"

#4. Ein giftiger Alien-Gasriese (Gelb-Grün, sehr chaotisch):

#```bash
#python gas_giant_generator.py --seed 999 --warp 60 --bands 25 --dark "#2E8B57" --mid "#9ACD32" --light "#ADFF2F" --accent "#FFFF00" --highlight "#F0FFF0"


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
        # mode='wrap' sorgt dafür, dass die Textur links/rechts nahtlos ist
        octave_noise = np.random.rand(height, width)
        smoothed = gaussian_filter(octave_noise, sigma=blur_radius / (i + 1), mode='wrap')
        noise += smoothed * amplitude
        amplitude *= 0.5
        
    return (noise - np.min(noise)) / (np.max(noise) - np.min(noise))

def generate_gas_giant_texture(seed, colors, warp_strength, band_frequency, blur_radius=15, resolution=(1024, 512)):
    """
    Generiert eine 2:1 Equirectangular Gasriesen-Textur.
    """
    width, height = resolution
    
    # 1. Basis-Rauschen für die Bänder erzeugen
    # Wir erzeugen ein Rauschen und stauchen es auf der Y-Achse extrem, um Streifen zu erhalten
    base_noise = generate_fractal_noise(width, height, octaves=3, blur_radius=blur_radius, seed=seed)
    
    # Y-Achse stauchen (führt zu horizontalen Bändern)
    y_coords = np.linspace(0, band_frequency, height)[:, np.newaxis]
    x_coords = np.linspace(0, 1, width)[np.newaxis, :]
    
    # Bänder aus Sinuswellen und Rauschen mischen
    bands = np.sin(y_coords * np.pi) * 0.5 + 0.5
    bands = bands + (base_noise * 0.5) # Rauschen einmischen für unregelmäßige Kanten
    bands = (bands - np.min(bands)) / (np.max(bands) - np.min(bands))

    # 2. Domain Warping (Turbulenzen/Verwirbelungen erzeugen)
    # Wir erzeugen Rauschen für die X- und Y-Verschiebung
    warp_x = generate_fractal_noise(width, height, octaves=4, blur_radius=blur_radius/2, seed=seed + 1)
    warp_y = generate_fractal_noise(width, height, octaves=4, blur_radius=blur_radius/2, seed=seed + 2)
    
    # Die Koordinaten basierend auf dem Rauschen verschieben
    # Dies erzeugt die typischen fließenden Gasriesen-Wirbel
    y_indices, x_indices = np.indices((height, width))
    y_indices_warped = np.clip(y_indices + (warp_y - 0.5) * warp_strength, 0, height - 1).astype(int)
    x_indices_warped = (x_indices + (warp_x - 0.5) * warp_strength).astype(int) % width # Wrap-around für X

    warped_bands = bands[y_indices_warped, x_indices_warped]

    # 3. Farb-Mapping (Colormap)
    # Farben aus Hex in RGB konvertieren
    def hex_to_rgb(hex_str): return mcolors.to_rgb(hex_str)
    
    # Erstelle eine benutzerdefinierte Colormap aus den übergebenen Farben
    color_points = [
        (0.0, hex_to_rgb(colors['dark'])),
        (0.3, hex_to_rgb(colors['mid'])),
        (0.6, hex_to_rgb(colors['light'])),
        (0.85, hex_to_rgb(colors['accent'])),
        (1.0, hex_to_rgb(colors['highlight']))
    ]
    cmap = mcolors.LinearSegmentedColormap.from_list("gas_giant", color_points)

    # 4. 3D-Relief-Schatten für die Bänder
    # Wir nutzen die Y-Gradienten, um einen kugelförmigen Schatten zu simulieren
    ls = LightSource(azdeg=315, altdeg=45)
    
    # Shade basierend auf den verzerrten Bändern
    rgb_image = cmap(warped_bands)
    shaded_rgb = ls.shade_rgb(rgb_image, warped_bands, vert_exag=2, blend_mode='soft')

    # Optional: Ein leichter "Lens Flare" Effekt (wie im Originalbild unten links)
    # Wir erzeugen einen weichen, hellen Kreis
    # flare_center = (int(height * 0.8), int(width * 0.1))
    # y, x = np.ogrid[:height, :width]
    # mask = (x - flare_center[1])**2 + (y - flare_center[0])**2 <= 50**2
    # shaded_rgb[mask] = shaded_rgb[mask] * 0.8 + 0.2 # Aufhellen

    # 5. Plotten und Speichern
    fig, ax = plt.subplots(figsize=(16, 8), facecolor='#0a0a0a')
    ax.imshow(shaded_rgb, interpolation='lanczos')
    ax.axis('off')
    
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.title(f"2:1 Gas Giant Texture | Seed: {seed} | Warp: {warp_strength} | Bands: {band_frequency}", 
              color='white', loc='right', fontsize=10, alpha=0.7)
    
    filename = f"gas_giant_seed_{seed}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Textur gespeichert als: {filename}")
    
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generiere eine 2:1 Equirectangular Gasriesen-Textur.")
    
    # Gleiche Struktur wie zuvor, aber neue Parameter für Gasriesen
    parser.add_argument('--seed', type=int, default=42, help='Zufalls-Seed für die Form der Bänder')
    parser.add_argument('--warp', type=float, default=30.0, help='Stärke der Verwirbelung (Turbulenzen)')
    parser.add_argument('--bands', type=float, default=15.0, help='Anzahl der horizontalen Bänder')
    parser.add_argument('--blur', type=int, default=20, help='Weichzeichnung der Bänder')
    
    # Farben (Standardwerte entsprechen dem Referenzbild)
    parser.add_argument('--dark', type=str, default='#3E2723', help='Dunkle Bänder')
    parser.add_argument('--mid', type=str, default='#8D6E63', help='Mittlere Bänder')
    parser.add_argument('--light', type=str, default='#D7CCC8', help='Helle Bänder')
    parser.add_argument('--accent', type=str, default='#F4A460', help='Akzentfarbe (Ocker/Gold)')
    parser.add_argument('--highlight', type=str, default='#FFF8DC', help='Höhepunkte (Creme/Weiß)')

    args = parser.parse_args()

    color_config = {
        'dark': args.dark,
        'mid': args.mid,
        'light': args.light,
        'accent': args.accent,
        'highlight': args.highlight
    }

    generate_gas_giant_texture(
        seed=args.seed, 
        colors=color_config, 
        warp_strength=args.warp, 
        band_frequency=args.bands, 
        blur_radius=args.blur
    )
