# Steam Icon Downloader

Descarga automática de iconos desde SteamDB. Ahora funciona como programa normal (CLI).

**Nota:** Este repositorio fue trabajado con ayuda de IA.

## Cambios principales

- Se removió la UI web y los archivos de `templates/static/web_server/desktop_app`.
- Backup completo creado en: `/workspaces/Steam-icons-downloader-backup`.
- Punto de entrada: `main.py` (modo consola).

## Uso rápido

1. Instala dependencias:

```bash
pip install -r requirements.txt
```

2. Ejecuta el programa:

```bash
python main.py
```

## Compilar ejecutable

Usa `build.py` (PyInstaller) para generar un binario "onefile".

```bash
pip install pyinstaller
python build.py
```

Nota: en este entorno la ejecución de PyInstaller falló con el error "Python was built without a shared library". Para generar un `.exe` de Windows recomendamos:

- Ejecutar `build.py` en una máquina Windows con PyInstaller.
- O configurar un workflow de GitHub Actions con `runs-on: windows-latest` para compilar automáticamente.

Si quieres, preparo el workflow y lo subo.

## Configuración

- **Windows:** `%USERPROFILE%\.steam-icon-downloader\config.json`
- **Linux / macOS:** `~/.steam-icon-downloader/config.json`

Edita `config.json` para ajustar `steam_path` o `browser_binary`.

## Salida

Los iconos se guardan en la ruta configurada en `config.json`.

## Backup

La copia completa del proyecto antes de eliminar la UI web está en:

```
/workspaces/Steam-icons-downloader-backup
```

## License

MIT License
