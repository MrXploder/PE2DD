# PE2DD

Port PE2PC 0.9.3 con recursos remasterizados a 8×. El repositorio contiene el código fuente, el ejecutable y la configuración. Los recursos PNG y MP4 se distribuyen mediante [GitHub Releases](https://github.com/MrXploder/PE2DD/releases), con manifiestos SHA-256.

## Instalar en otro equipo

Necesitas Git, Python 3.11 o posterior, unos 11 GB de espacio libre y tus dos discos CHD originales de **Parasite Eve II (USA)**. En Linux o Steam Deck también necesitas Steam con Proton 10.0 o Proton Experimental. Windows puede ejecutar el port directamente.

```sh
git clone https://github.com/MrXploder/PE2DD.git
cd PE2DD
python3 instalar.py
```

En Windows ejecuta `py -3 instalar.py` si Python está disponible mediante el lanzador de Python.

El instalador descarga los paquetes de la versión fijada en `release-assets.json`, comprueba sus huellas y coloca los recursos en `datos/mods/pe2dd`. Puedes reejecutarlo: verifica los archivos existentes y conserva los archivos locales diferentes, que tendrás que respaldar o mover si deseas instalar esa versión.

Coloca tus discos en `discos/` con estos nombres:

- `Parasite Eve II (USA) (Disc 1).chd`
- `Parasite Eve II (USA) (Disc 2).chd`

También puedes copiarlos desde una carpeta existente con `python3 instalar.py --discs /ruta/a/discos`. Los discos, partidas guardadas y prefijos de Proton se mantienen localmente.

Para jugar en Linux o Steam Deck ejecuta `./jugar.sh`. Se puede indicar otro Proton mediante `PROTON_PATH="/ruta/al/proton" ./jugar.sh`. En Windows usa `jugar.cmd`.

### Instalación sin conexión y verificación

Si ya descargaste todos los archivos ZIP del Release, usa:

```sh
python3 instalar.py --assets-dir /ruta/a/los/zip
python3 instalar.py --verify-only
```

El manifiesto `mod-assets.sha256` registra los recursos individuales de la versión. La suma de los ZIP se encuentra en `release-assets.json` y en `SHA256SUMS` del Release.
