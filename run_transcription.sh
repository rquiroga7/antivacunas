#!/bin/bash
# Script para ejecutar la transcripción con GPU (GTX 1080)
# Usa el entorno conda whisper_gpu con PyTorch 1.13.1 + CUDA 11.7

echo "🚀 Activando entorno whisper_gpu..."
source ~/anaconda3/etc/profile.d/conda.sh
conda activate whisper_gpu

echo "📍 GPU detectada:"
python -c "import torch; print(f'   {torch.cuda.get_device_name(0)}')"

echo ""
echo "▶️  Iniciando transcripción..."
cd "$(dirname "$0")"
python transcribe_youtube.py
