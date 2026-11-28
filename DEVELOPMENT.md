# Building and publishing OpenROAD

The initial matrix is `linux-64` with CPython 3.12. Rerender matrix or workflow changes with `conda smithy rerender`. Build and run the package smoke tests with `./build-locally.py linux_64_python3.12.____cpython` from the feedstock root.

The package uses conda-forge for dependencies and publishes to `duyhieu/main`. Install with:

```sh
conda install --strict-channel-priority -c duyhieu -c conda-forge openroad
```

To enable CI publishing, add a `duyhieu` Anaconda.org token with upload access as the GitHub Actions repository secret `BINSTAR_TOKEN`. Uploads are limited to `main`.
