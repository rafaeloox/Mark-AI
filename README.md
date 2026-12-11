# Mark-AI

Independent artificial intelligence research and engineering project. Target launch: 2030. Mark-AI develops its own neural architectures, weights, reasoning and inference. Its initial customer is our company's CRM; implementation of that CRM is outside this repository. No external AI provider, pretrained third-party weights, distillation from third-party models or automatic external inference fallback is part of the target architecture.

## Documentation
- [Roadmap and phase gates](PLANO.md)
- [Architecture](ARQUITETURA.md)
- [Cats Models](FAMILIA.md)
- [Constitution](CONSTITUTION.md)
- [Security](SEGURANCA.md)
- [Documentation index](docs/README.md)
- [Actual project status](ESTADO.md)
- [Development instructions](AGENTS.md)

## Existing CPU prototype (legacy experiment, not the product)
Python 3.10+:
```sh
python mark.py modexp 5 65537 101
python mark.py double 17 2 2 5 1
python mark.py hkdf sha256 48
python mark.py isaac modexp 5 3 7
python -m unittest -v
```
The arithmetic engine is deterministic and limited to supported teaching operations. The historical media CLI generates procedural samples with synthetic symbol sequences; its names and roles do not describe the approved neural models. Existing tests and fixtures are preserved as historical evidence. See [legacy notes](docs/archive/PROTOTYPE.md). The historical third-party inference adapter is disabled; ask/evaluate/compare are retained only as compatibility commands that reject execution. No neural weights or training results are claimed by this documentation.

## Repository layout
The core is organized into domain packages under `mark_core/`; tests live in `tests/`, historical prototype implementations in `mark_core/legacy/`, and scientific evaluation data in `evaluation/`. The root scripts `mark.py` and `media_models.py` are compatibility entry points, not places for new implementations. See the [code organization contract](docs/engineering/CODE-ORGANIZATION.md).

## Development
Develop locally with CPU-first tests through 2027. Actual neural training is planned for late 2027, subject to funding, approved data and safety gates. Do not provision paid infrastructure or start training without explicit budget approval. Product, code, evaluation examples and commits use US English; internal documentation may use Portuguese.

## CPU foundation
```sh
python -m mark_core models
python -m mark_core tokenize "Hello, Mark!"
python -m unittest -v tests.test_foundation
```
The catalog is untrained. The byte tokenizer and causal attention are CPU reference implementations. The policy module assumes a trusted principal; the in-process stop supervisor is cooperative and not a production security boundary. No external inference is available. See [foundation scope](docs/architecture/CPU-FOUNDATION.md).
