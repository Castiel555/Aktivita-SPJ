# Hybridný RAG asistent – spustenie

Krátky návod na inštaláciu a spustenie projektu.

na spustenie celého naraz už spolu s inštaláciami stači 

```bash
python run_all.py
```

## 1. Vytvorenie prostredia

Odporúčané je použiť Python 3.10 alebo novší.

```bash
conda create -n SPJ python=3.10
conda activate SPJ
```
## 2. Inštalácia knižníc

```bash
pip install -r requirements.txt
```

## 3. Lokálne modely cez Ollama

Projekt používa lokálne modely cez Ollama, takže nie je potrebný platený API kľúč.

Najprv je potrebné mať nainštalovanú Ollama aplikáciu. Potom stiahnite použité modely:

```bash
ollama pull llama3.2:3b
ollama pull qwen2.5:3b
```

## 4. Vytvorenie indexu

```bash
python scripts/build_index.py
```

## 5. Spustenie evaluácie

```bash
python run_eval.py
```

Výstupy sa uložia do priečinka:

```text
outputs/
```

Najdôležitejšie súbory:

```text
outputs/results.csv
outputs/comparison_table.csv
outputs/plots/
outputs/traces/
```

## 6. Spustenie živého dema

Demo ukáže úspešnú RAG odpoveď, odmietnutie otázky mimo témy a odmietnutie prompt injection útoku:

```bash
python scripts/run_demo.py
```

## 7. Poznámka

Projekt používa lokálne modely:

```text
AGENT_MODEL = llama3.2:3b
JUDGE_MODEL = qwen2.5:3b
```

Preto sú náklady v evaluácii `cost_usd = 0.0`. Reálnym nákladom je hlavne čas výpočtu a výkon počítača.
