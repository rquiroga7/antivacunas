#!/usr/bin/env python3
"""
YouTube Video Transcription Script
===================================
Transcribes specific time segments from a YouTube video to text.
Uses yt-dlp for downloading, ffmpeg for audio extraction, and OpenAI Whisper for transcription.

Video: Audiencia Cámara de Diputados - 27 de noviembre de 2025
"""

import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime

# Configuration
VIDEO_URL = "https://www.youtube.com/live/KGR2odS4U3w"
OUTPUT_DIR = Path(__file__).parent / "transcriptions"
AUDIO_DIR = Path(__file__).parent / "audio_segments"

# Time segments to transcribe (start, end, name)
SEGMENTS = [
    ("0:14:35", "2:26:47", "panel_1"),
    ("2:30:13", "4:05:14", "panel_2"),
    ("4:48:28", "6:02:51", "panel_3"),
]

# Orators list for reference in transcriptions
ORATORS_INFO = """
PANEL 1 (0:14:35 - 2:26:47):
- 0:14:35 - Dr. BOTTA, Oscar - Médico Pediatra
- 0:29:25 - Dra. SANGORRÍN, Marcela - Bióloga e investigadora del CONICET
- 0:46:01 - STOLKINER, Pablo Javier - Licenciado en Administración e investigador
- 0:59:10 - Dr. BORINI, Mario - Médico Epidemiólogo
- 1:11:36 - RAZONA, Julio - Abogado
- 1:25:29 - Dr. GETTOR, José Luis Rogelio - Médico Emergentólogo
- 1:40:43 - Moderadora
- 1:41:53 - Dr. BOTTA, Oscar - Médico Pediatra
- 1:47:10 - PAUSA
- 2:12:45 - NAZAR, Federico - Coordinador del Consejo Mundial de la Salud en Argentina

PANEL 2 (2:30:13 - 4:05:14):
- 2:30:13 - Dr. YAHBES, Eduardo Ángel - Médico Pediatra
- 2:43:06 - Lic. DIBLASI, Lorena - Biotecnóloga
- 3:02:58 - Moderadora
- 3:04:27 - ROCA, Pablo Sebastián - Abogado
- 3:17:30 - Moderadora
- 3:19:21 - Dr. SALAZAR CISNEROS, Ramiro Alberto - Médico Epidemiólogo
- 3:31:08 - Dr. OZOLS, Andrés - Doctor en Física
- 3:44:19 - GONZÁLEZ VALCARCE, Andrés - Abogado
- 3:58:00 - Dra. LANGER, Lucía - Médica Pediatra y Neumonóloga

PANEL 3 (4:48:28 - 6:02:51):
- 4:48:28 - Dra. BRANDOLINO, Chinda - Médica Legista y Forense
- 5:05:27 - Dra. LENS, Viviana - Médica Geriatra
- 5:16:37 - IANNOLFI, Miguel Luis Marcelo - Abogado
- 5:28:39 - Moderadora
- 5:29:08 - Dr. HUELMO, Xavier - Médico
- 5:38:31 - Dra. SZABÓ, Ana - Médica Pediatra y Homeópata
- 5:50:00 - ARISTEO, Iliana - Abogada
"""


def check_dependencies():
    """Check if required tools are installed."""
    print("🔍 Verificando dependencias...")
    
    dependencies = {
        "yt-dlp": "yt-dlp --version",
        "ffmpeg": "ffmpeg -version",
    }
    
    missing = []
    for name, cmd in dependencies.items():
        try:
            subprocess.run(cmd.split(), capture_output=True, check=True)
            print(f"  ✅ {name} instalado")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"  ❌ {name} NO encontrado")
            missing.append(name)
    
    # Check whisper (Python package)
    try:
        import whisper
        print(f"  ✅ whisper instalado")
    except ImportError:
        print(f"  ❌ whisper NO encontrado")
        missing.append("openai-whisper")
    
    if missing:
        print(f"\n⚠️  Faltan dependencias: {', '.join(missing)}")
        print("\nPara instalar:")
        print("  sudo apt install ffmpeg  # o brew install ffmpeg en macOS")
        print("  pip install yt-dlp openai-whisper")
        return False
    
    return True


def time_to_seconds(time_str: str) -> int:
    """Convert time string (H:MM:SS or MM:SS) to seconds."""
    parts = time_str.split(":")
    if len(parts) == 3:
        h, m, s = map(int, parts)
        return h * 3600 + m * 60 + s
    elif len(parts) == 2:
        m, s = map(int, parts)
        return m * 60 + s
    return int(parts[0])


def download_audio(url: str, output_path: Path) -> Path:
    """Download audio from YouTube video."""
    # Check for any existing audio file (could be .m4a, .webm, .opus, etc.)
    output_path.mkdir(parents=True, exist_ok=True)
    existing_files = list(output_path.glob("full_audio.*"))
    if existing_files:
        audio_file = existing_files[0]
        print(f"  ℹ️  Audio ya descargado: {audio_file}")
        return audio_file
    
    print(f"  📥 Descargando audio de YouTube...")
    print(f"      (Esto puede tomar varios minutos para un video de 6 horas)")
    
    # Output template without extension - yt-dlp will add the correct one
    output_template = str(output_path / "full_audio.%(ext)s")
    
    cmd = [
        "yt-dlp",
        "-f", "bestaudio/best",  # More flexible format selection
        "-o", output_template,
        "--no-playlist",
        "--extractor-args", "youtube:player_client=web",  # Use web client
        "--user-agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "--no-check-certificates",
        "--geo-bypass",
        url
    ]
    
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("  ⚠️  Primer intento falló, probando con cliente Android...")
        cmd_alt = [
            "yt-dlp",
            "-f", "bestaudio/best",
            "-o", output_template,
            "--no-playlist",
            "--extractor-args", "youtube:player_client=android",
            "--no-check-certificates",
            "--geo-bypass",
            url
        ]
        subprocess.run(cmd_alt, check=True)
    
    # Find the downloaded file
    downloaded_files = list(output_path.glob("full_audio.*"))
    if not downloaded_files:
        raise RuntimeError("No se pudo encontrar el archivo de audio descargado")
    
    audio_file = downloaded_files[0]
    print(f"  ✅ Audio descargado: {audio_file}")
    return audio_file


def extract_segment(audio_file: Path, start: str, end: str, output_file_base: Path) -> Path:
    """Extract a time segment from the audio file using ffmpeg."""
    # Check if segment already exists (with any extension)
    base_name = output_file_base.stem if output_file_base.suffix else output_file_base.name
    parent = output_file_base.parent
    existing = list(parent.glob(f"{base_name}.*"))
    existing = [f for f in existing if f.suffix in ['.m4a', '.webm', '.opus', '.mp3', '.wav', '.ogg', '.mp4']]
    if existing:
        print(f"  ℹ️  Segmento ya existe: {existing[0].name}")
        return existing[0]
    
    start_sec = time_to_seconds(start)
    end_sec = time_to_seconds(end)
    duration = end_sec - start_sec
    
    print(f"  ✂️  Extrayendo segmento: {start} - {end} (duración: {duration//60}m {duration%60}s)")
    
    # Use same extension as source file
    output_with_ext = parent / f"{base_name}{audio_file.suffix}"
    
    cmd = [
        "ffmpeg",
        "-i", str(audio_file),
        "-ss", str(start_sec),
        "-t", str(duration),
        "-vn",  # No video
        "-acodec", "copy",
        "-y",  # Overwrite if exists
        str(output_with_ext)
    ]
    
    subprocess.run(cmd, capture_output=True, check=True)
    print(f"  ✅ Segmento extraído: {output_with_ext.name}")
    return output_with_ext


def seconds_to_timestamp(seconds: float) -> str:
    """Convert seconds to H:MM:SS format."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours}:{minutes:02d}:{secs:02d}"


def transcribe_audio(audio_file: Path, output_file: Path, model_name: str = "medium", segment_start: str = "0:00:00") -> str:
    """Transcribe audio file using Whisper."""
    import whisper
    import torch
    
    # Calculate offset in seconds for absolute timestamps
    segment_start_seconds = time_to_seconds(segment_start)
    
    if output_file.exists():
        print(f"  ℹ️  Transcripción ya existe: {output_file.name}")
        return output_file.read_text(encoding="utf-8")
    
    print(f"  🎙️  Transcribiendo con Whisper (modelo: {model_name})...")
    print(f"      Esto puede tomar varios minutos por segmento...")
    
    # Force CPU usage to avoid CUDA compatibility issues
    # Check if CUDA is available and working
    device = "cpu"
    if torch.cuda.is_available():
        try:
            # Test if CUDA actually works
            test_tensor = torch.zeros(1).cuda()
            device = "cuda"
            print(f"      Usando GPU (CUDA)")
        except Exception as e:
            print(f"      ⚠️ GPU no compatible, usando CPU")
            device = "cpu"
    else:
        print(f"      Usando CPU (puede ser lento)")
    
    # Load model on the appropriate device
    model = whisper.load_model(model_name, device=device)
    
    # Transcribe with Spanish language hint
    result = model.transcribe(
        str(audio_file),
        language="es",  # Spanish
        task="transcribe",
        verbose=False,
        fp16=False  # Disable FP16 for better CPU compatibility
    )
    
    # Save transcription
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Save plain text
    text = result["text"]
    output_file.write_text(text, encoding="utf-8")
    
    # Also save with ABSOLUTE timestamps (relative to original video)
    timestamps_file = output_file.with_suffix(".timestamps.txt")
    with open(timestamps_file, "w", encoding="utf-8") as f:
        f.write(f"# Timestamps absolutos del video original\n")
        f.write(f"# Segmento inicia en: {segment_start}\n\n")
        for segment in result["segments"]:
            # Add segment start offset to get absolute time
            abs_start = segment_start_seconds + segment["start"]
            abs_end = segment_start_seconds + segment["end"]
            text_seg = segment["text"]
            # Format as H:MM:SS
            start_ts = seconds_to_timestamp(abs_start)
            end_ts = seconds_to_timestamp(abs_end)
            f.write(f"[{start_ts} - {end_ts}] {text_seg}\n")
    
    print(f"  ✅ Transcripción guardada: {output_file.name}")
    print(f"  ✅ Con timestamps: {timestamps_file.name}")
    
    return text


def main():
    """Main function to orchestrate the transcription process."""
    print("=" * 70)
    print("🎬 TRANSCRIPTOR DE VIDEO DE YOUTUBE")
    print("=" * 70)
    print(f"\nVideo: {VIDEO_URL}")
    print(f"Segmentos a transcribir: {len(SEGMENTS)}")
    print()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    print()
    
    # Create output directories
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    
    # Step 1: Download full audio
    print("📦 PASO 1: Descargando audio del video")
    print("-" * 40)
    audio_file = download_audio(VIDEO_URL, AUDIO_DIR)
    print()
    
    # Step 2: Extract segments
    print("📦 PASO 2: Extrayendo segmentos de audio")
    print("-" * 40)
    segment_files = []
    for start, end, name in SEGMENTS:
        segment_file_base = AUDIO_DIR / f"segment_{name}"
        actual_segment_file = extract_segment(audio_file, start, end, segment_file_base)
        segment_files.append((actual_segment_file, name, start, end))
    print()
    
    # Step 3: Transcribe each segment
    print("📦 PASO 3: Transcribiendo segmentos")
    print("-" * 40)
    
    # Ask user for model size
    print("\nModelos disponibles de Whisper:")
    print("  - tiny   : Más rápido, menor precisión (~1GB VRAM)")
    print("  - base   : Rápido, precisión aceptable (~1GB VRAM)")
    print("  - small  : Buen balance (~2GB VRAM)")
    print("  - medium : Buena precisión (~5GB VRAM) [RECOMENDADO para español]")
    print("  - large  : Máxima precisión (~10GB VRAM)")
    print()
    
    model_choice = input("Selecciona modelo (tiny/base/small/medium/large) [medium]: ").strip().lower()
    if model_choice not in ["tiny", "base", "small", "medium", "large"]:
        model_choice = "medium"
    
    print(f"\nUsando modelo: {model_choice}")
    print()
    
    transcriptions = []
    for segment_file, name, start, end in segment_files:
        print(f"\n🎯 Procesando: {name} ({start} - {end})")
        output_file = OUTPUT_DIR / f"transcription_{name}.txt"
        text = transcribe_audio(segment_file, output_file, model_name=model_choice, segment_start=start)
        transcriptions.append((name, start, end, text))
    
    # Step 4: Create combined transcription
    print("\n📦 PASO 4: Creando transcripción combinada")
    print("-" * 40)
    
    combined_file = OUTPUT_DIR / "transcription_COMPLETA.txt"
    with open(combined_file, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("TRANSCRIPCIÓN COMPLETA\n")
        f.write("Audiencia Cámara de Diputados de la Nación Argentina\n")
        f.write("27 de noviembre de 2025\n")
        f.write("=" * 80 + "\n\n")
        f.write("LISTA DE ORADORES:\n")
        f.write(ORATORS_INFO)
        f.write("\n" + "=" * 80 + "\n\n")
        
        for name, start, end, text in transcriptions:
            f.write(f"\n{'='*80}\n")
            f.write(f"{name.upper().replace('_', ' ')} ({start} - {end})\n")
            f.write(f"{'='*80}\n\n")
            f.write(text)
            f.write("\n\n")
    
    print(f"  ✅ Transcripción completa: {combined_file}")
    
    print("\n" + "=" * 70)
    print("✨ ¡PROCESO COMPLETADO!")
    print("=" * 70)
    print(f"\nArchivos generados en: {OUTPUT_DIR}")
    print("\nArchivos de transcripción:")
    for f in OUTPUT_DIR.glob("*.txt"):
        size_kb = f.stat().st_size / 1024
        print(f"  📄 {f.name} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
