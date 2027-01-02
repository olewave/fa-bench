# SPX Aligner

Track 1, mode A. The worker aligns the English transcript to word timestamps
using [SPX Aligner 0.1.0rc2](https://huggingface.co/SurdAI/spx-aligner/tree/bb4dfd700b6d6520f26ac65ab5d22ab8c1336249).
The installer pins the source and weights together and verifies the SHA-256
manifest before installing the package in a separate Python 3.12 environment.

## Reproduce the clean Buckeye test

Use Linux with uv and sha256sum. From the repository root, activate the
FA-Bench environment and set FABENCH_BUCKEYE_ROOT to the extracted corpus
directory containing the speaker directories. Obtain the corpus separately.

```bash
bash evals/aligners/spx_pro/download_and_install.sh
python evals/gen_config.py --corpus buckeye --subset test --tools spx_pro
python -m fabench run --config evals/aligners/spx_pro/en/buckeye/test/origin/config.yaml
```

The same recipe runs every cell with quality `pro`, language `en`, and
automatic device and precision selection. Use CUDA_VISIBLE_DEVICES to select
a GPU. Run each complete cell separately. Within a cell the worker sorts
clips by duration and then item ID, and processes eight clips per batch.
Batch composition can affect predictions. A failed batch is retried clip by
clip so the harness can record individual failures.
