# Map sources

- `layout.py` turns the real map (`real-map.js`) into the cartoon layout in `../assets/geo.js`: island shape, streets, blocks, building lots, the Battery lawn and the edge of the water. Run it from this folder with Python 3 and `shapely` installed.
- `../assets/city.js` draws everything and is edited directly.
- `../content.js` holds the projects and everything the people say (`says`, `city`, `nearby`, `moods`).
- Wall Street is adjusted by hand at the top of `city.js` (`WALLST` and `G.lm.nyse`): lots there are matched by their position in `geo.js`, so check them if you rerun `layout.py`.
