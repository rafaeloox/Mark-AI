# Mark-AI

Mark-AI is a local command-line prototype for US English questions about the mathematics of internet cryptography. Its arithmetic tools run on Python 3.10+ using the standard library.

## Try a calculation

From the repository root, run any of these commands.

```sh
python mark.py modexp 5 65537 101
python mark.py double 17 2 2 5 1
python mark.py hkdf sha256 48
```

The second command doubles the point (5, 1) on the curve with coefficients (2, 2) over the field of order 17. It returns `Slope = 13. 2P = (6, 3).` The HKDF command counts expansion blocks. The curve command is intended for small prime fields and public teaching examples.

## Ask a local model

Start a trusted local inference server that implements OpenAI-compatible chat completions. Pass the model ID configured on that server. The client connects to 127.0.0.1 and performs no model download. Review the server's own logging and network settings before sending private data.

```sh
python mark.py ask --model nvidia/NVIDIA-Nemotron-Nano-9B-v2 --mode on "How many SHA-256 expansion blocks supply 48 bytes?"
python mark.py evaluate --model nvidia/NVIDIA-Nemotron-Nano-9B-v2 --mode off
python mark.py evaluate --model nvidia/NVIDIA-Nemotron-Nano-9B-v2 --mode on
python mark.py evaluate --model Qwen/Qwen2.5-7B-Instruct
```

Use `--port` to override 8000. Model answers are labeled unverified. The arithmetic commands provide a separate calculation for the supported operations. The evaluator sends each input with formatting instructions and records the exact match and elapsed time. Equivalent answers with different formatting can fail this check. Assess explanation quality separately using the development rubric. Reserve `--suite heldout.jsonl` for the final comparison. Evaluation exits with 0 for all matches, 1 for a mismatch, and 2 for an execution error.

Run `python -m unittest -v` to check arithmetic, invalid inputs, and the local model interface. See the [project status](ESTADO.md) for model and security validation progress.

## Compare a proposed change

Change one variable per experiment. For example, run the same Nemotron revision and server with reasoning off and on.

```sh
python mark.py compare --baseline nvidia/NVIDIA-Nemotron-Nano-9B-v2 --baseline-mode off --candidate nvidia/NVIDIA-Nemotron-Nano-9B-v2 --candidate-mode on
```

Each development case goes to both configurations. For separate local servers, set `--baseline-port` and `--candidate-port`. The report lists gains, regressions, shared successes, and shared failures. Exit code 1 means at least one previously passing case failed. Exit code 0 means the run completed without a new exact-match failure, even if both configurations still failed every case. An execution error exits with 2 and the partial report has no summary.

Record model revisions, server settings, the hypothesis, and the observed trade-offs. Recheck apparent gains across repeated runs. Review explanation quality and latency separately before evaluating a finalist on the held-out suite.

## Model family

These first media prototypes generate small files locally on CPU. Each fits a first-order Markov model to its own small set of synthetic symbol sequences, samples a new sequence, and renders it. The training examples and renderers are in `media_models.py`. A seed controls the variation. They generate procedural samples with fixed styles and do not accept text prompts.

| Name | Output | Try it |
| --- | --- | --- |
| Pew | Short synthesized sound effect, 16 kHz mono WAV | `python mark.py generate Pew effect.wav --seed 7` |
| Neko | Synthesized melody, 16 kHz mono WAV | `python mark.py generate Neko melody.wav --seed 7` |
| Lily | Warm, symmetric color mosaic, 128 × 128 PNG | `python mark.py generate Lily mosaic.png --seed 7` |
| Ravena | Dark, symmetric color mosaic, 128 × 128 PNG | `python mark.py generate Ravena dusk.png --seed 7` |
| Popcorn | Four-second motion study, 64 × 64 H.264 MP4 | `python mark.py generate Popcorn motion.mp4 --seed 7` |
| Isaac | Exact modular arithmetic, point doubling, and HKDF block counts | `python mark.py isaac modexp 5 3 7` |

Popcorn requires FFmpeg with the libx264 encoder. Use a fresh output filename for each generation. Isaac exposes the existing arithmetic engine under its product name. The local language model connection remains a separate experimental interface.
