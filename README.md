![DataPilot AI](assets/cover.png)

# DataPilot AI — Data Engineering Assistant

**Shaik Shohel · Adaptive Intelligence Challenge · HackCulture**

DataPilot is a LoRA adapter for Qwen3-4B-Base. It answers questions about data pipelines, including SQL debugging, PySpark transformations and Kafka consumer lag. The project includes two Kaggle notebooks and a local Python interface.

[Run the Kafka demo](https://www.kaggle.com/code/shohelsk/datapilot-ai-qwen3-fine-tuned-inference-demo) · [Kaggle model](https://www.kaggle.com/models/shohelsk/datapilot-ai-data-engineering-assistant) · [Hugging Face adapter](https://huggingface.co/shohel18/adaption_data_pipeline_qa_samples) · [Augmented dataset](https://www.kaggle.com/datasets/shohelsk/datapilot-ai-data-engineering-q-and-a-dataset)

## Try it locally

Use a clean Python 3.11 environment. A GPU with 16 GB VRAM is recommended. CPU inference uses float32 and needs roughly 22 GB of available RAM. The first run downloads the adapter if missing and retrieves the [base model](https://huggingface.co/Qwen/Qwen3-4B-Base) separately.

```sh
python -m venv .venv
# Windows PowerShell
.venv/Scripts/Activate.ps1
# On Linux or macOS use source .venv/bin/activate instead
python -m pip install -r requirements.txt
python datapilot.py --verify-only
python datapilot.py
python datapilot.py "How do I diagnose a skewed Kafka partition?"
```

The script checks the original adapter's SHA-256 digest before loading it. If the automatic download fails, download version 1 of the Kaggle adapter and place adapter_model.safetensors inside adapter/. Keep the bundled tokenizer and template alongside it.

## Reproduce the notebooks

| Notebook | Kaggle input | Runtime |
| --- | --- | --- |
| [Inference](notebooks/DataPilot_T4.ipynb) | DataPilot model, qwen3-4b-lora version 1 | T4 with Internet enabled |
| [Dataset exploration](notebooks/DataPilot_Dataset_Explorer.ipynb) | Augmented JSON dataset linked above | CPU |

The inference notebook removes incompatible torchao versions below 0.16 in the Kaggle session. Run it in a fresh session. The dataset notebook checks record counts and duplicates and charts keyword mentions.

## Data and training

Adaptive Data by Adaption produced an augmented dataset of 20,140 examples. The local data folder includes a 100-example starting set, 151 revised pairs and a separate 321/12 train/test experiment. These CSVs are development materials. The exact training split used by the hosted service is unconfirmed.

To rebuild the experimental CSVs from their local fixtures, run the following from the project root. This overwrites the two generated CSVs. The generator executes the bundled Python and SQLite fixtures, so review edits before running it.

```sh
cd data
python build/make.py
```

AutoScientist by Adaption handled supervised fine-tuning. The [adapter configuration](adapter/adapter_config.json) specifies rank 64, alpha 128 and seven attention and MLP projections. The [training log](training/trainer_state.json) records 408 steps over four epochs and final evaluation loss of 0.7384. AutoScientist displayed an 82.4% gain. Its precise metric and baseline were not captured, so this figure cannot establish accuracy.

## Checking the Kafka result

With 90,000 events pending and 1,500 processed against 1,200 arrivals per second, the backlog shrinks by 300 per second. A steady workload clears in **300 seconds**. The Kaggle GPU run got that time right but exceeded the requested word limit, printed stray characters and described equal rates incorrectly. At 1,500 arrivals the backlog stays constant. At 1,600 it grows by 100 events per second.

Review generated code before running it. A single example cannot establish production reliability.

## Scope and reuse

The hosted AutoScientist training service and web interface are external. This repository contains the exported artifacts and local inference path. Large model weights and the augmented JSON are distributed through the links above. Check the source pages for model and dataset licenses before redistribution.
