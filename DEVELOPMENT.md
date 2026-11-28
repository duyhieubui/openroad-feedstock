# Building and publishing OpenROAD

The `linux-64` matrix follows conda-forge's CPython variants (currently 3.11–3.14). Rerender matrix or workflow changes with `conda smithy rerender`. From the feedstock root, build and run the package smoke tests for one variant with `./build-locally.py linux_64_python3.12.____cpython`, using the appropriate filename stem from `.ci_support/`.

The package uses conda-forge for dependencies and publishes to `duyhieu/main`. Install with:

```sh
conda install --strict-channel-priority -c duyhieu -c conda-forge openroad
```

To enable CI publishing, add a `duyhieu` Anaconda.org token with upload access as the GitHub Actions repository secret `BINSTAR_TOKEN`. Uploads are limited to `main`.
