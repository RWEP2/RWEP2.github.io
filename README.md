<h1 align="center">RWEP · Read-Wire-Execute-Print</h1>

<h3 align="center">A language model written as code, not weights: it turns a question into a small program, runs it exactly and prints the reply.</h3>

<p align="center">
  <a href="https://rwep2.github.io/"><img src="https://img.shields.io/badge/website-rwep2.github.io-1a56db.svg" alt="Website: rwep2.github.io" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--2.0--or--later-blue.svg" alt="License: GPL-2.0-or-later" /></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B%2C%20zero%20dependencies-0b7a4b.svg" alt="Python 3.10 or newer, zero dependencies" />
  <img src="https://img.shields.io/badge/GPU-not%20needed-a85208.svg" alt="No GPU needed" />
</p>

<p align="center">
  <b>🌐 Website: <a href="https://rwep2.github.io/">rwep2.github.io</a></b> ·
  <a href="https://rwep2.github.io/site/how-it-works/">How it works</a> ·
  <a href="https://rwep2.github.io/site/paper/">Paper</a> ·
  <a href="https://rwep2.github.io/site/paper/rwep-paper.pdf">PDF</a> ·
  <a href="https://rwep2.github.io/site/rwep-vs-llm/">RWEP vs LLMs</a> ·
  <a href="https://rwep2.github.io/site/faq/">FAQ</a> ·
  <a href="https://rwep2.github.io/site/resources/">Resources</a> ·
  <a href="https://rwep2.github.io/site/about/">About</a>
</p>

<p align="center">
  <a href="https://rwep2.github.io/"><img src="site-src/static/media/social-card.png" width="88%" alt="RWEP: a language model written as code, not weights. Four stages: Read, Wire, Execute, Print." /></a>
</p>

**RWEP** stands for **Read-Wire-Execute-Print**. A large language model multiplies its way through billions of stored weights to choose each next word. RWEP keeps what it knows as code and readable facts, so answering means running a few steps on an ordinary CPU. This repository holds the paper, the website and a small **abstract model** you can run. The full RWEP engine is not included.

## 📦 What is here

| Item | What it is | Links |
|---|---|---|
| 📄 **Paper** | The concept, short code listings, worked examples, reply times and limits. | [Read online](https://rwep2.github.io/site/paper/) · [PDF](https://rwep2.github.io/site/paper/rwep-paper.pdf) |
| 🧩 **Abstract model** | The four stages in one Python file with no dependencies. | [Source](abstract/rwep_abstract.py) · [Tests](tests/test_rwep_abstract.py) |
| 🔎 **Walkthrough** | One question followed from the words you type to the reply. | [How it works](https://rwep2.github.io/site/how-it-works/) |
| ⚖️ **Comparison** | Where RWEP fits and where a neural model is the better choice. | [RWEP vs LLMs](https://rwep2.github.io/site/rwep-vs-llm/) |

---

## 🧠 How RWEP works

| Stage | What it does |
|---|---|
| **1. Read** | Gives each word a meaning, such as a goal, an item or an amount |
| **2. Wire** | Connects the meanings into a graph of steps |
| **3. Execute** | Runs every step exactly, over stored facts |
| **4. Print** | Puts the result into words |

In the abstract model, the whole cycle is four function calls:

```python
def answer(message: str, world: World) -> str:
    meanings = read(message, world)
    steps = wire(meanings)
    results = execute(steps, world)
    return print_reply(steps, results)
```

## ▶️ Try the abstract model

```bash
python3 abstract/rwep_abstract.py "Can I afford the pizza and the pasta?"
```

Its small shop has a budget of 20, a pizza at 12 and pasta at 9. A kettle arrives on Wednesday, and a toaster has no recorded delivery day.

| Question | Reply |
|---|---|
| Can I afford the pizza and the pasta? | No, you are 1 short. |
| If I add 5, can I afford the pizza and the pasta? | With 5 more: Yes, with 4 left. |
| Which is cheaper, the pizza or the pasta? | The pasta is cheaper, by 3. |
| Will the toaster arrive before Friday? | I don't know: no delivery day for toaster is recorded. |

---

## ⚡ Why write a language model as code

| Benefit | Details |
|---|---|
| **Fast replies** | The full engine's median reply took 7 to 92 ms across 16 kinds of message, on an Apple M1 Pro using only the CPU. |
| **Ordinary hardware** | No weight file to load and no GPU to rent. |
| **Exact arithmetic** | Totals, limits and comparisons are calculated, not predicted. |
| **Reasons you can check** | Every reply has a list of steps behind it. |
| **Edits without retraining** | Change a fact and the next reply uses it. |

---

## 🔗 Official language model resources

The [resources page](https://rwep2.github.io/site/resources/) explains when each link is useful.

### Official language model documentation

| Resource | What it covers |
|---|---|
| [OpenAI API documentation](https://developers.openai.com/api/docs) | Guides and reference for building with OpenAI models. |
| [Claude documentation](https://platform.claude.com/docs/en/home) | Anthropic's guides to Claude models, prompting, tools and the API. |
| [Gemini API documentation](https://aistudio.google.com/docs) | Google's guides for the Gemini models and API. |
| [Llama models](https://github.com/meta-llama/llama-models) | Meta's repository for the Llama models, with model cards and licences. |
| [Mistral documentation](https://docs.mistral.ai/) | Models, API and deployment guides from Mistral AI. |
| [Cohere documentation](https://docs.cohere.com/) | Text generation, embeddings and reranking for search. |
| [DeepSeek API documentation](https://api-docs.deepseek.com/) | How to call DeepSeek models. |
| [Qwen documentation](https://qwen.readthedocs.io/en/latest/) | Running, fine-tuning and deploying the Qwen models. |
| [Amazon Bedrock user guide](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html) | Models from several companies through one AWS service. |
| [Microsoft Foundry documentation](https://learn.microsoft.com/en-us/azure/foundry/) | Building with language models on Azure. |

### Run a language model on your own computer

| Resource | What it covers |
|---|---|
| [Ollama documentation](https://docs.ollama.com/) | Download a model and chat with it from the command line. |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Language model inference in C and C++, including on a CPU. |
| [Hugging Face Transformers](https://huggingface.co/docs/transformers/index) | The widely used Python library for loading and running models. |
| [vLLM documentation](https://docs.vllm.ai/en/latest/) | Serving models to many users at once. |
| [ONNX Runtime documentation](https://onnxruntime.ai/docs/) | Running trained models across many kinds of hardware. |
| [OpenVINO documentation](https://docs.openvino.ai/) | Intel's toolkit for faster inference on its hardware. |
| [MLX documentation](https://ml-explore.github.io/mlx/build/html/index.html) | Apple's array framework for machine learning on Apple silicon. |
| [PyTorch documentation](https://docs.pytorch.org/docs/stable/index.html) | The framework that many language models are built with. |

### Learn how language models work

| Resource | What it covers |
|---|---|
| [Introduction to Large Language Models](https://developers.google.com/machine-learning/crash-course/llm) | A short lesson from Google's Machine Learning Crash Course. |
| [Machine Learning Glossary](https://developers.google.com/machine-learning/glossary) | Google's definitions of terms such as token, weight and parameter. |
| [Hugging Face LLM Course](https://huggingface.co/learn/llm-course/chapter1/1) | A free, hands-on course on Transformers and language models. |
| [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/) | The draft third edition of Jurafsky and Martin's textbook, free to read. |
| [Stanford CS224N](https://web.stanford.edu/class/cs224n/) | Course page for Natural Language Processing with Deep Learning. |
| [Attention Is All You Need](https://arxiv.org/abs/1706.03762) | The 2017 paper that introduced the Transformer. |
| [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165) | The GPT-3 paper. |
| [Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361) | How model size, data and computing power affect performance. |

### Language models that use code and tools

| Resource | What it covers |
|---|---|
| [PAL: Program-aided Language Models](https://arxiv.org/abs/2211.10435) | A neural model writes a program, and an interpreter works out the answer. |
| [Toolformer](https://arxiv.org/abs/2302.04761) | A language model learns when to call tools such as a calculator. |
| [A Survey on Hallucination in Large Language Models](https://arxiv.org/abs/2311.05232) | Why models state things that are not true, and ways to reduce it. |
| [Language Models Don't Always Say What They Think](https://arxiv.org/abs/2305.04388) | Evidence that a model's written explanation can differ from its real reasons. |

### Symbolic and neurosymbolic AI

| Resource | What it covers |
|---|---|
| [Neurosymbolic AI: The 3rd Wave](https://arxiv.org/abs/2012.05876) | An overview of combining learning with reasoning, cited in the RWEP paper. |
| [Logic-Based Artificial Intelligence](https://plato.stanford.edu/entries/logic-ai/) | Background from the Stanford Encyclopedia of Philosophy. |
| [Computational Linguistics](https://plato.stanford.edu/entries/computational-linguistics/) | How computers have been used to understand language. |
| [SWI-Prolog manual](https://www.swi-prolog.org/pldoc/doc_for?object=manual) | Reference for a popular logic programming system. |
| [Z3 guide](https://microsoft.github.io/z3guide/) | Microsoft Research's theorem prover, with examples that run in the browser. |
| [clingo](https://potassco.org/clingo/) | Answer set programming: describe a problem and let the solver find solutions. |
| [RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/) | The W3C introduction to storing facts as linked data. |
| [OWL 2 overview](https://www.w3.org/TR/owl2-overview/) | The W3C standard for describing concepts and how they relate. |

### Tools for working with language

| Resource | What it covers |
|---|---|
| [spaCy 101](https://spacy.io/usage/spacy-101) | The main ideas of the spaCy library, explained for beginners. |
| [NLTK](https://www.nltk.org/) | A Python toolkit often used for teaching language processing. |
| [Stanza](https://stanfordnlp.github.io/stanza/) | Stanford's Python tools for analysing text in many languages. |
| [Universal Dependencies](https://universaldependencies.org/) | A shared way to describe grammar across languages. |

### Python for the abstract model

| Resource | What it covers |
|---|---|
| [The Python Tutorial](https://docs.python.org/3/tutorial/index.html) | The official starting point for the language. |
| [fractions](https://docs.python.org/3/library/fractions.html) | Exact numbers, used for every calculation in the abstract model. |
| [dataclasses](https://docs.python.org/3/library/dataclasses.html) | Used for worlds, meanings and steps. |
| [typing](https://docs.python.org/3/library/typing.html) | Type hints, used throughout the code. |
| [graphlib](https://docs.python.org/3/library/graphlib.html) | Sorts a graph so that each step runs after the ones it needs. |
| [unittest](https://docs.python.org/3/library/unittest.html) | The testing tool behind the model's tests. |

### Evaluation, safety and licences

| Resource | What it covers |
|---|---|
| [HELM](https://crfm.stanford.edu/helm/) | Stanford's open framework for evaluating language models. |
| [MLPerf Inference](https://mlcommons.org/benchmarks/inference-datacenter/) | Industry benchmarks for how fast systems run trained models. |
| [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) | US guidance on managing AI risks. |
| [EU AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) | The European Commission's page on its AI law. |
| [GNU GPL version 2](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html) | The full text of the licence used by the abstract model. |
| [SPDX: GPL-2.0-or-later](https://spdx.org/licenses/GPL-2.0-or-later.html) | The standard short name for that licence. |

---

## ❓ Questions

<details>
<summary><b>Is RWEP a large language model?</b></summary>

It does a similar job, taking plain language in and giving plain language back, but it is built differently. Its knowledge and reasoning are code and readable data instead of numeric weights, and it covers a narrower range of topics.
</details>

<details>
<summary><b>Can RWEP give wrong answers?</b></summary>

Yes. The steps are calculated exactly, but a question can be misread and the wrong steps wired. The steps are visible, so you can check what was understood.
</details>

<details>
<summary><b>What is RWEP not good at?</b></summary>

Open-ended writing, broad general knowledge and topics it has not been taught. A neural large language model is the better choice for those.
</details>

<details>
<summary><b>Is the full engine in this repository?</b></summary>

No. This repository has the concept, the paper and the abstract model. The full engine is not published here.
</details>

More answers are in the [FAQ](https://rwep2.github.io/site/faq/).

---

## 📝 Cite

```bibtex
@misc{monad-one/rwep,
  title  = {RWEP: A Language Model Written as Code},
  author = {Sengar, Abhishek},
  year   = {2026},
  url    = {https://rwep2.github.io/site/paper/}
}
```

---

## 🔎 Keywords

rwep, read wire execute print, language model as code, language model without weights, llm without gpu, llm alternative, cpu language model, fast language model, symbolic ai, neurosymbolic ai, llm documentation, llm resources, run llm locally, explainable ai, interpretable language model, question answering, exact arithmetic, program synthesis from language, python

---

## 📄 License

Copyright (C) 2026 Abhishek Sengar

The RWEP abstract model and website are free software: you can redistribute them and/or modify them under the terms of the **GNU General Public License, version 2 or (at your option) any later version** (`GPL-2.0-or-later`), as published by the Free Software Foundation.

They are distributed in the hope that they will be useful, but **without any warranty**, without even the implied warranty of merchantability or fitness for a particular purpose. See the [`LICENSE`](LICENSE) file for the full text.

The fonts in `site-src/static/fonts/` keep their own SIL Open Font License, with the licence texts beside them.
