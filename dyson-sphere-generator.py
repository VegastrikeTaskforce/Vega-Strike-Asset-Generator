#Dyson Sphere Interior Texture Generator – Vollständige Version

#Hier ist der komplette, überarbeitete Generator mit eingebackener Sonnenbeleuchtung, Ambient Occlusion, Sonnen-Glow und allen Modi.

#Installation

#```bash
#pip install numpy matplotlib scipy

#Verwendungsbeispiele

#1. Erdähnliche, fast geschlossene Sphäre (Standard)

#85% Land, uniforme Beleuchtung, Äquator-Glow.

#```bash
#python dyson_sphere_generator.py --seed 42 --mode continental_closed --coverage 0.9
#```

#2. Vollständig geschlossen (100% Land)

#```bash
#python dyson_sphere_generator.py --seed 42 --coverage 1.0 --cities 0.7 --sun-glow 0.2
#```

#3. Physikalisch korrekt (kein Glow, uniform)

#```bash
#python dyson_sphere_generator.py --seed 42 --sun-glow 0 --sun-intensity 1.0
#```

#4. Mega-Struktur mit Solar-Kollektoren

#```bash
#python dyson_sphere_generator.py --seed 100 --mode megastructure --solar-arrays 0.4 --panel-grid 25
#```

#5. Hybrid (Erde + Mega-Bauwerk)

#```bash
#python dyson_sphere_generator.py --seed 7 --mode hybrid --coverage 0.9 --cities 0.6 --rings 3
#```

#6. Aera-Design (Lila/Gold, passend zu den Cockpits)

#```bash
#python dyson_sphere_generator.py --seed 42 --mode hybrid --coverage 0.9 \
#  --color-void "#1a1030" --color-land "#3a2050" --color-highland "#5a3a70" \
#  --color-city "#b48cff" --color-hub "#d4af37" --color-ring "#8b0066" \
#  --color-panel "#0a0510" --sun-color "#c8a0ff" --sun-glow 0.4
#```

#7. Industrie-Sphäre (düster, schmutzig)

#```bash
#python dyson_sphere_generator.py --seed 666 --mode megastructure \
#  --color-land "#3a3a3a" --color-city "#ff6600" --color-panel "#050505" \
#  --color-solar-dark "#2a1a0a" --color-solar-bright "#ffaa00" \
#  --solar-arrays 0.5 --sun-intensity 0.7 --sun-color "#ffaa66" --sun-glow 0.15
#```

#8. Pol-Glow (künstlerisch, betont die Kugelform)

#```bash
#python dyson_sphere_generator.py --seed 42 --sun-glow 0.3 --sun-glow-pos poles
#```

#9. Klassische 3D-Beleuchtung (falls du doch Richtungslicht willst)

#```bash
#python dyson_sphere_generator.py --seed 42 --no-bake-sun
#```

#Was die Sonnen-Beleuchtung genau macht

#Die Funktion bake_sun_lighting() führt vier Schritte aus:

#Schritt Was passiert Effekt
#1. Uniforme Skalierung rgb * sun_intensity Alle Farben werden gleichmäßig heller/dunkler
#2. Warme Tönung 15% Sonnenfarbe einmischen Die Textur bekommt einen warmen Stich (z.B. Gelb/Orange)
#3. Ambient Occlusion Vertiefungen (terrain < 0.5) werden abgedunkelt Krater und Täler wirken plastischer
#4. Sonnen-Glow Ein helles Band (Äquator/Pol/uniform) wird addiert Künstlerischer Effekt: "die Sonne scheint durch"

#Warum das physikalisch korrekt ist

#Auf einer Dyson-Sphäre mit zentraler Sonne gilt:

#· Jeder Punkt der Innenseite ist gleich weit von der Sonne entfernt (Radius der Sphäre).
#· Die Beleuchtungsstärke ist daher überall identisch (Inverse-Square-Law liefert konstanten Wert).
#· Es gibt keine Schattenrichtung (die Sonne ist in alle Richtungen gleich).
#· Es gibt keinen Tag/Nacht-Zyklus (außer durch Rotation der Sphäre selbst, was aber die Beleuchtung nicht ändert).

#Deshalb ist --bake-sun (uniform) der physikalisch korrekte Modus. Der --sun-glow ist rein künstlerisch und kann ausgeschaltet werden (--sun-glow 0).

#Die Textur ist selbstleuchtend

#Wichtig für die Engine-Integration:

#· Die Textur enthält keine echte Lichtquelle – sie ist nur eine Farbtextur.
#· Die "Sonne" wird durch die eingebackene Helligkeit und den Glow vorgetäuscht.
#· In der Engine muss die Textur als Emissive Map (oder zumindest als "unkritisch beleuchtet") behandelt werden, damit sie nicht von einer echten Lichtquelle überschrieben wird.
#· Wenn du eine echte Sonne im Zentrum renderst (3D-Mesh), kannst du sie als Sprite mit hoher Helligkeit darstellen – aber die Textur braucht das nicht.

#Damit ist der Generator vollständig und du kannst alle Modi und Beleuchtungsvarianten für deine Dyson-Sphären nutzen.


import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LightSource
from scipy.ndimage import gaussian_filter, sobel
import argparse

# =========================================================
# HILFSFUNKTIONEN
# =========================================================
def generate_fractal_noise(width, height, octaves, blur_radius, seed):
    """Nahtloses fraktales Rauschen (X-Achse wrappt)."""
    np.random.seed(seed)
    noise = np.zeros((height, width))
    amplitude = 1.0
    for i in range(octaves):
        octave = np.random.rand(height, width)
        smoothed = gaussian_filter(octave, sigma=blur_radius / (i + 1), mode='wrap')
        noise += smoothed * amplitude
        amplitude *= 0.5
    return (noise - np.min(noise)) / (np.max(noise) - np.min(noise))

def hex_to_rgb(h):
    return np.array(mcolors.to_rgb(h))

# =========================================================
# SONNEN-BELEUCHTUNG (BAKED LIGHTING)
# =========================================================
def bake_sun_lighting(rgb, terrain, sun_color='#fff4e0',
                      glow_intensity=0.3, glow_position='equator',
                      sun_intensity=1.0, ao_strength=0.3):
    """
    Backt die Sonnenbeleuchtung in die Textur ein.
    
    Physikalisch korrekt für eine Dyson-Sphäre:
    - Sonne im Zentrum → uniforme Beleuchtung (kein Tag/Nacht)
    - Keine Schattenrichtung (jeder Punkt gleich weit entfernt)
    - Warme Farbtönung durch den Stern
    - Ambient Occlusion in Vertiefungen (Krater, Täler)
    - Optionaler künstlerischer Glow
    """
    height, width = rgb.shape[:2]
    
    # 1. Uniforme Beleuchtung (skaliert alles gleichmäßig)
    rgb = rgb * sun_intensity
    
    # 2. Warme Sonnenfärbung (leichter Farbstich)
    sun_rgb = hex_to_rgb(sun_color)
    # Mische 15% der Sonnenfarbe in jede Textur-Farbe
    rgb = rgb * 0.85 + (rgb * sun_rgb) * 0.15
    
    # 3. Ambient Occlusion (dunkler in Vertiefungen)
    # Negative Krümmung → Terrain-Wert unter 0.5 → dunkler
    ao = 1.0 - np.clip((0.5 - terrain) * ao_strength * 2, 0, ao_strength)
    rgb = rgb * ao[..., None]
    
    # 4. Optionaler Sonnen-Glow (künstlerischer Effekt)
    if glow_intensity > 0:
        y_norm = np.linspace(-1, 1, height)[:, None]
        
        if glow_position == 'equator':
            # Heller Band am Äquator – "die Sonne scheint durch die Mitte"
            glow = np.exp(-(y_norm ** 2) / 0.1) * glow_intensity
        elif glow_position == 'poles':
            # Glow an den Polen (künstlerisch, betont die Kugelform)
            glow = np.exp(-((np.abs(y_norm) - 1) ** 2) / 0.1) * glow_intensity
        elif glow_position == 'uniform':
            # Gleichmäßiger Glow (physikalisch)
            glow = np.ones((height, 1)) * glow_intensity
        else:  # 'none'
            glow = np.zeros((height, 1))
        
        rgb = rgb + glow * sun_rgb[None, None, :]
    
    return np.clip(rgb, 0, 1)

# =========================================================
# HAUPTGENERATOR
# =========================================================
def generate_dyson_sphere_texture(seed, colors, mode='continental_closed',
                                   coverage=0.85, city_density=0.5,
                                   pole_hubs=True, equatorial_rings=2,
                                   panel_grid=30, solar_arrays=0.3,
                                   bake_sun=True, sun_color='#fff4e0',
                                   sun_intensity=1.0, sun_glow=0.3,
                                   sun_glow_pos='equator', ao_strength=0.3,
                                   resolution=(1024, 512)):
    """
    Generiert eine 2:1 Equirectangular-Textur für die Innenseite einer Dyson-Sphäre.
    """
    width, height = resolution
    np.random.seed(seed)
    
    # === 1. Basisterrain ===
    terrain = generate_fractal_noise(width, height, octaves=6, blur_radius=15, seed=seed)
    panel_lines = np.zeros((height, width), dtype=bool)
    
    # === 2. Modus-spezifische Masken ===
    if mode == 'megastructure':
        land_mask = np.ones((height, width), dtype=bool)
        y_idx, x_idx = np.indices((height, width))
        warp = generate_fractal_noise(width, height, octaves=3, blur_radius=20, seed=seed + 50)
        gx = np.abs(np.sin((x_idx + warp * 15) * np.pi / panel_grid))
        gy = np.abs(np.sin((y_idx + warp * 15) * np.pi / panel_grid))
        panel_lines = (gx > 0.92) | (gy > 0.92)
        terrain = terrain * 0.2 + 0.8
        
    elif mode == 'hybrid':
        sea_level = 1.0 - coverage
        land_mask = terrain > sea_level
        y_idx, x_idx = np.indices((height, width))
        warp = generate_fractal_noise(width, height, octaves=3, blur_radius=20, seed=seed + 50)
        gx = np.abs(np.sin((x_idx + warp * 10) * np.pi / panel_grid))
        gy = np.abs(np.sin((y_idx + warp * 10) * np.pi / panel_grid))
        panel_lines = ((gx > 0.93) | (gy > 0.93)) & land_mask
        
    else:  # continental_closed
        sea_level = 1.0 - coverage
        land_mask = terrain > sea_level
    
    # === 3. Farb-Zuweisung ===
    c_void = hex_to_rgb(colors['void'])
    c_land = hex_to_rgb(colors['land'])
    c_highland = hex_to_rgb(colors['highland'])
    c_city = hex_to_rgb(colors['city_glow'])
    c_hub = hex_to_rgb(colors['pole_hub'])
    c_ring = hex_to_rgb(colors['orbital_ring'])
    c_panel = hex_to_rgb(colors['panel_line'])
    
    rgb = np.zeros((height, width, 3))
    
    # Void/Ozean
    rgb[~land_mask] = c_void
    
    # Land mit Höhenverlauf
    if mode in ('continental_closed', 'hybrid'):
        sea_level = 1.0 - coverage
        land_elev = np.clip((terrain - sea_level) / max(1.0 - sea_level, 0.001), 0, 1)
        land_elev[~land_mask] = 0
        rgb[land_mask] = (c_land * (1 - land_elev[land_mask, None]) +
                          c_highland * land_elev[land_mask, None])
    else:  # megastructure
        rgb[:] = c_land * (0.7 + 0.3 * terrain[..., None])
    
    # === 4. Städte-Netzwerk ===
    city_noise = generate_fractal_noise(width, height, octaves=3, blur_radius=2, seed=seed + 100)
    city_threshold = 1.0 - city_density
    city_mask = (city_noise > city_threshold) & land_mask
    rgb[city_mask] = c_city
    
    # === 5. Panel-Linien ===
    if mode in ('megastructure', 'hybrid'):
        rgb[panel_lines] = c_panel
    
    # === 6. Solar-Kollektoren ===
    if mode == 'megastructure' and solar_arrays > 0:
        solar_noise = generate_fractal_noise(width, height, octaves=2, blur_radius=8, seed=seed + 200)
        solar_mask = solar_noise > (1.0 - solar_arrays)
        solar_base = hex_to_rgb(colors['solar_dark'])
        solar_edge = hex_to_rgb(colors['solar_bright'])
        rgb[solar_mask] = solar_base
        edges = np.abs(sobel(solar_mask.astype(float)))
        rgb[edges > 0.1] = solar_edge
    
    # === 7. Pol-Hubs ===
    if pole_hubs:
        y_norm = np.linspace(0, 1, height)[:, None]
        north_hub = np.broadcast_to(y_norm < 0.06, (height, width)).copy()
        south_hub = np.broadcast_to(y_norm > 0.94, (height, width)).copy()
        rgb[north_hub] = c_hub
        rgb[south_hub] = c_hub
    
    # === 8. Äquator-Ringe ===
    if equatorial_rings > 0:
        y_norm = np.linspace(-1, 1, height)[:, None]
        for i in range(equatorial_rings):
            pos = (i - (equatorial_rings - 1) / 2) * 0.35
            ring_mask = np.abs(y_norm - pos) < 0.015
            rgb[np.broadcast_to(ring_mask, (height, width))] = c_ring
    
    rgb = np.clip(rgb, 0, 1)
    
    # === 9. Beleuchtung ===
    if bake_sun:
        # Dyson-Sphäre: Sonne in die Textur einbacken (uniform, kein Richtungslicht)
        shaded = bake_sun_lighting(
            rgb, terrain,
            sun_color=sun_color,
            glow_intensity=sun_glow,
            glow_position=sun_glow_pos,
            sun_intensity=sun_intensity,
            ao_strength=ao_strength
        )
    else:
        # Klassische 3D-Relief-Beleuchtung (für erdähnliche Anwendungen)
        ls = LightSource(azdeg=315, altdeg=45)
        shaded = ls.shade_rgb(rgb, terrain, vert_exag=2.5, blend_mode='soft')
    
    return shaded

# =========================================================
# HAUPTPROGRAMM
# =========================================================
def main():
    parser = argparse.ArgumentParser(
        description="Dyson Sphere Interior Texture Generator (2:1 Equirectangular)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Beispiele:
  # Erdähnliche, fast geschlossene Sphäre (Standard)
  python dyson_sphere_generator.py --seed 42 --mode continental_closed --coverage 0.9

  # Vollständig geschlossen (100% Land)
  python dyson_sphere_generator.py --seed 42 --coverage 1.0 --cities 0.7

  # Mega-Struktur mit Solar-Kollektoren
  python dyson_sphere_generator.py --seed 100 --mode megastructure --solar-arrays 0.4

  # Hybrid (Erde + Mega-Bauwerk)
  python dyson_sphere_generator.py --seed 7 --mode hybrid --coverage 0.9 --rings 3

  # Aera-Design (Lila/Gold)
  python dyson_sphere_generator.py --seed 42 --mode hybrid \\
      --color-void "#1a1030" --color-land "#3a2050" --color-city "#b48cff"
        """
    )
    
    # === Kern-Parameter ===
    parser.add_argument('--seed', type=int, default=42, help='Zufalls-Seed')
    parser.add_argument('--mode', choices=['continental_closed', 'megastructure', 'hybrid'],
                        default='continental_closed', help='Textur-Modus')
    parser.add_argument('--coverage', type=float, default=0.85,
                        help='Land-Bedeckung (0.5 bis 1.0). 1.0 = vollständig geschlossen')
    parser.add_argument('--cities', type=float, default=0.5, help='Stadt-Dichte (0 bis 1)')
    parser.add_argument('--pole-hubs', action='store_true', default=True)
    parser.add_argument('--no-pole-hubs', dest='pole_hubs', action='store_false')
    parser.add_argument('--rings', type=int, default=2, help='Anzahl Äquator-Ringe')
    parser.add_argument('--panel-grid', type=int, default=30, help='Panel-Grid-Größe')
    parser.add_argument('--solar-arrays', type=float, default=0.3,
                        help='Anteil Solar-Kollektoren (megastructure)')
    parser.add_argument('--resolution', type=int, nargs=2, default=[1024, 512],
                        help='Auflösung (Breite Höhe). Standard: 1024 512')
    
    # === Beleuchtung ===
    parser.add_argument('--bake-sun', action='store_true', default=True,
                        help='Sonne in die Textur einbacken (Standard für Dyson-Sphäre)')
    parser.add_argument('--no-bake-sun', dest='bake_sun', action='store_false',
                        help='Klassische 3D-Relief-Beleuchtung nutzen')
    parser.add_argument('--sun-color', type=str, default='#fff4e0',
                        help='Farbe der Sonnenbeleuchtung (Hex)')
    parser.add_argument('--sun-intensity', type=float, default=1.0,
                        help='Gesamthelligkeit (1.0 = physikalisch, <1.0 = dunkler)')
    parser.add_argument('--sun-glow', type=float, default=0.3,
                        help='Intensität des Sonnen-Glows (0 = aus)')
    parser.add_argument('--sun-glow-pos', choices=['equator', 'poles', 'uniform', 'none'],
                        default='equator', help='Position des Sonnen-Glows')
    parser.add_argument('--ao-strength', type=float, default=0.3,
                        help='Stärke der Ambient Occlusion (0 = aus)')
    
    # === Farben ===
    parser.add_argument('--color-void', type=str, default='#0a1f2e', help='Void/Ozean')
    parser.add_argument('--color-land', type=str, default='#4a6741', help='Land')
    parser.add_argument('--color-highland', type=str, default='#8b7355', help='Hochland')
    parser.add_argument('--color-city', type=str, default='#ffdd66', help='Stadt-Lichter')
    parser.add_argument('--color-hub', type=str, default='#d4af37', help='Pol-Hubs')
    parser.add_argument('--color-ring', type=str, default='#8b0000', help='Äquator-Ringe')
    parser.add_argument('--color-panel', type=str, default='#1a1a1a', help='Panel-Linien')
    parser.add_argument('--color-solar-dark', type=str, default='#1a3a5c', help='Solar dunkel')
    parser.add_argument('--color-solar-bright', type=str, default='#66ccff', help='Solar hell')
    
    args = parser.parse_args()
    
    colors = {
        'void': args.color_void, 'land': args.color_land, 'highland': args.color_highland,
        'city_glow': args.color_city, 'pole_hub': args.color_hub,
        'orbital_ring': args.color_ring, 'panel_line': args.color_panel,
        'solar_dark': args.color_solar_dark, 'solar_bright': args.color_solar_bright,
    }
    
    print(f"Generiere Dyson-Sphäre: mode={args.mode}, coverage={args.coverage}, "
          f"bake_sun={args.bake_sun}, seed={args.seed}")
    
    texture = generate_dyson_sphere_texture(
        seed=args.seed, colors=colors, mode=args.mode,
        coverage=args.coverage, city_density=args.cities,
        pole_hubs=args.pole_hubs, equatorial_rings=args.rings,
        panel_grid=args.panel_grid, solar_arrays=args.solar_arrays,
        bake_sun=args.bake_sun, sun_color=args.sun_color,
        sun_intensity=args.sun_intensity, sun_glow=args.sun_glow,
        sun_glow_pos=args.sun_glow_pos, ao_strength=args.ao_strength,
        resolution=tuple(args.resolution)
    )
    
    fig, ax = plt.subplots(figsize=(16, 8), facecolor='black')
    ax.imshow(texture, interpolation='lanczos')
    ax.axis('off')
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    
    lighting_mode = "baked sun (uniform)" if args.bake_sun else "3D relief"
    plt.title(f"Dyson Sphere | {args.mode} | cov={args.coverage} | "
              f"{lighting_mode} | seed={args.seed}",
              color='white', loc='right', fontsize=10, alpha=0.7)
    
    filename = f"dyson_sphere_{args.mode}_seed_{args.seed}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Gespeichert: {filename}")
    plt.show()

if __name__ == "__main__":
    main()
