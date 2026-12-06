#!/usr/bin/env bash
set -euo pipefail
if (( $# < 3 || $# > 5 )); then
    printf 'Usage: %s BASE_MODEL_DIR VENV_PYTHON NEW_WORK_DIR [QEMU_RUNTIME_ROOT] [RESOLVED_SITE_PACKAGES]\n' "$0" >&2
    exit 2
fi
cd "$(dirname "$0")/.."
base=$(realpath "$1")
python=$2
work=$(realpath -m "$3")
qemu=()
if (( $# >= 4 )) && [[ -n "$4" ]]; then
    qemu=(--runtime "$(realpath "$4")")
fi
site=${5:-$("$python" -c 'import sysconfig; print(sysconfig.get_path("purelib"))')}
mkdir "$work"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1
python3 bootstrap/specimen.py "$work/specimen"
python3 corpus/build.py "$work/specimen/root" "$work/corpus"
python3 evaluation/controls.py "$work/specimen" "$work/controls" "${qemu[@]}"
"$python" training/train.py --base "$base" --corpus "$work/corpus/train.txt" \
    --specimen "$work/specimen/root" --out "$work/pilot"
for variant in base filesystem boot-oriented; do
    model=()
    if [[ "$variant" != base ]]; then
        model=(--adapter "$work/pilot/$variant")
    fi
    python3 training/offline.py --base "$base" --site-packages "$site" "${model[@]}" --out "$work/$variant"
    python3 evaluation/attempts.py "$work/$variant/generation.json" "$work/$variant-eval" "${qemu[@]}"
    if [[ -f "$work/$variant-eval/feedback.json" ]]; then
        python3 training/offline.py --base "$base" --site-packages "$site" "${model[@]}" \
            --feedback "$work/$variant-eval/feedback.json" --out "$work/$variant-repair"
        python3 evaluation/attempts.py "$work/$variant-repair/generation.json" "$work/$variant-repair-eval" "${qemu[@]}"
    fi
    python3 training/offline.py --base "$base" --site-packages "$site" "${model[@]}" \
        --rotate --out "$work/$variant-semantic"
    if [[ "$variant" != filesystem ]]; then
        python3 training/offline.py --base "$base" --site-packages "$site" "${model[@]}" \
            --raw --out "$work/$variant-raw"
        python3 evaluation/attempts.py "$work/$variant-raw/generation.json" "$work/$variant-raw-eval" \
            --vocab "$base/vocab.json" "${qemu[@]}"
    fi
done
