# YouTube Video Transcription Tool

## Descripción
Este script transcribe segmentos específicos de un video largo de YouTube a texto, utilizando:
- **yt-dlp**: Para descargar el audio del video
- **ffmpeg**: Para extraer segmentos de audio específicos
- **OpenAI Whisper**: Para transcripción de audio a texto (funciona localmente, gratis)

## Requisitos del Sistema

### Dependencias del sistema
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install ffmpeg python3-pip

# macOS (con Homebrew)
brew install ffmpeg python3
```

### Dependencias de Python
```bash
pip install yt-dlp openai-whisper
```

### Requisitos de hardware
- **RAM**: Mínimo 8GB (16GB recomendado para modelos medium/large)
- **GPU** (opcional pero recomendado): NVIDIA con CUDA para aceleración
- **Espacio en disco**: ~5GB para el audio + modelos de Whisper

## Uso

### Ejecución básica
```bash
python transcribe_youtube.py
```

### El script:
1. Verifica las dependencias instaladas
2. Descarga el audio del video de YouTube
3. Extrae los 3 segmentos de tiempo especificados
4. Transcribe cada segmento usando Whisper
5. Genera archivos de texto con las transcripciones

## Segmentos a transcribir

| Segmento | Inicio | Fin | Duración |
|----------|--------|-----|----------|
| Panel 1 | 0:14:35 | 2:26:47 | ~2h 12min |
| Panel 2 | 2:30:13 | 4:05:14 | ~1h 35min |
| Panel 3 | 4:48:28 | 6:02:51 | ~1h 14min |

**Total a transcribir**: ~5 horas de audio

## Modelos de Whisper

| Modelo | Precisión | VRAM | Velocidad |
|--------|-----------|------|-----------|
| tiny | ⭐ | ~1GB | Muy rápido |
| base | ⭐⭐ | ~1GB | Rápido |
| small | ⭐⭐⭐ | ~2GB | Moderado |
| **medium** | ⭐⭐⭐⭐ | ~5GB | Lento |
| large | ⭐⭐⭐⭐⭐ | ~10GB | Muy lento |

**Recomendación para español**: Usar modelo `medium` o `large` para mejor precisión.

## Archivos generados

```
transcriptions/
├── transcription_panel_1.txt          # Panel 1 (texto plano)
├── transcription_panel_1.timestamps.txt # Panel 1 con timestamps
├── transcription_panel_2.txt          # Panel 2 (texto plano)
├── transcription_panel_2.timestamps.txt # Panel 2 con timestamps
├── transcription_panel_3.txt          # Panel 3 (texto plano)
├── transcription_panel_3.timestamps.txt # Panel 3 con timestamps
└── transcription_COMPLETA.txt         # Todo combinado

audio_segments/
├── full_audio.m4a                     # Audio completo descargado
├── segment_panel_1.m4a                # Segmento 1
├── segment_panel_2.m4a                # Segmento 2
└── segment_panel_3.m4a                # Segmento 3
```

## Tiempo estimado de procesamiento

Con una GPU NVIDIA moderna:
- **Panel 1** (~2h audio): ~15-30 min
- **Panel 2** (~1.5h audio): ~10-20 min
- **Panel 3** (~1.25h audio): ~10-15 min

Sin GPU (solo CPU):
- Multiplicar tiempos por 3-5x

## Solución de problemas

### Error: "yt-dlp not found"
```bash
pip install --upgrade yt-dlp
```

### Error: "ffmpeg not found"
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg
```

### Error: "CUDA out of memory"
Usar un modelo más pequeño:
```python
# En el script, cambiar a modelo 'small' o 'base'
```

### El video no se puede descargar
Verificar que el video sea público y la URL sea correcta.

## Notas técnicas

- El script guarda progreso: si se interrumpe, puede continuar desde donde quedó
- Los archivos de audio y transcripciones ya existentes no se sobrescriben
- Whisper detecta automáticamente el idioma, pero forzamos español para mejor precisión
