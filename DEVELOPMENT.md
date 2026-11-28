# Building and publishing OpenROAD

The `linux-64` matrix builds CPython 3.11–3.15. Rerender matrix or workflow changes with `conda smithy rerender`. From the feedstock root, build and run the package smoke tests for one variant with `./build-locally.py linux_64_python3.15.____cp315`, using the appropriate filename stem from `.ci_support/`.

The package uses conda-forge for dependencies and publishes to the `conda-forge` label under `duyhieu`. Install with:

```sh
conda install --strict-channel-priority -c duyhieu/label/conda-forge -c conda-forge openroad
```

To enable CI publishing, add a `duyhieu` Anaconda.org token with upload access as the GitHub Actions repository secret `BINSTAR_TOKEN`. Uploads are limited to `main`.
