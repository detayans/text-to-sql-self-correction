# Dataset setup

The study uses **Spider 1.0**, the original cross-domain Text-to-SQL benchmark (Yu et al., 2018), not Spider 2.0.

1. Visit https://yale-lily.github.io/spider and follow the original dataset download instructions. The upstream repository is https://github.com/taoyds/spider.
2. Review the applicable dataset and underlying database terms before use or redistribution.
3. Extract the dataset under `data/spider/`. A typical structure is:

```text
data/spider/
  dev.json
  database/
    concert_singer/
      concert_singer.sqlite
  ...
```

The runner searches recursively for exactly one `dev.json` and indexes SQLite files by filename stem. Do not mix multiple dataset versions. The recorded experiment used 100 randomly selected eligible dev examples with seed 42 across 18 databases, no training or fine-tuning. The intended sample indices are in `results/config.json`. If database availability or input ordering differs, the reproduction sample may change; compare the new config against the archived one.

The benchmark, raw questions, reference SQL, returned database rows, and question-level generated SQL are not redistributed in this repository. To regenerate them, run the live experiment locally. Raw local files under `data/` and `runs/` are ignored by Git.

Citation: Yu, T., Zhang, R., Yang, K., Yasunaga, M., Wang, D., Li, Z., Ma, J., Li, I., Yao, Q., Roman, S., Zhang, Z., & Radev, D. (2018). Spider: A large-scale human-labeled dataset for complex and cross-domain semantic parsing and text-to-SQL task. EMNLP. https://aclanthology.org/D18-1425/
