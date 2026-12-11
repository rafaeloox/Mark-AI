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
The arithmetic engine is deterministic and limited to supported teaching operations. The historical media CLI generates procedural samples with synthetic symbol sequences; its names and roles do not describe the approved neural models. Existing tests and fixtures are preserved as historical evidence. See [legacy notes](docs/archive/PROTOTYPE.md). Do not activate the old third-party inference adapter for Mark development. No neural weights or training results are claimed by this documentation.

## Development
Develop locally with CPU-first tests through 2027. Actual neural training is planned for late 2027, subject to funding, approved data and safety gates. Do not provision paid infrastructure or start training without explicit budget approval. Product, code, evaluation examples and commits use US English; internal documentation may use Portuguese.
