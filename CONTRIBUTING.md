# Contributing

See also the more detailed [contributing guide](https://docs.nomad-lab.eu/howto/develop/contrib.html) in the documentation.

Run `python3 scripts/check_licenses.py` to check copyright and license metadata and
get fix instructions. Install REUSE with `pipx install reuse` if needed.
See `--help` for options.

We maintain two git repositories that you can contribute to. The default choice for
external contributors should be the [GitHub project](https://github.com/FAIRmat-NFDI/nomad)
project. Please you the normal [GitHub-Flow](https://docs.github.com/get-started/quickstart/github-flow) targeting the `develop` branch.

NOMAD's [GitHub project](https://github.com/FAIRmat-NFDI/nomad) always contains the current `develop` branch.
It can be used to report issues, fork the project, and to create pull requests. After review, pull requests
will be pushed to the GitLab project and merged there.

NOMAD's [GitLab project](https://gitlab.mpcdf.mpg.de/nomad-lab/nomad-FAIR) at [MPCDF](https://www.mpcdf.mpg.de/)
is used for the main development activities. It runs all CI/CD pipelines and official deployments.
It is openly readable, but requires an MPCDF account for active contributions.

Most sub-modules, e.g. NOMAD's parsers, are hosted in individual projects on GitHub
within the [nomad-coe organization](https://github.com/nomad-coe).

## Static type checking

From the repository root, with the development dependencies installed, run
`ty check nomad tests`. CI runs the same check and fails on new errors or
warnings. The checked-in [`ty-baseline.json`](ty-baseline.json) records existing
findings; it does not disable any rules.

Migration baselines, measured with the `dev_python` Docker target (Linux,
Python 3.13.11, pinned `requirements-dev.txt`):

| Checker | Scope | Diagnostics before applying a baseline |
| --- | --- | ---: |
| mypy 2.3.1, with the configuration at `d18900560` | `nomad tests` (454 source files) | 0 |
| ty 1.2.0 | `nomad tests` | 2,141 (1,421 in `nomad`, 720 in `tests`) |

Dependency versions can change ty's results. If a local check differs or you
need to refresh the baseline, use the CI environment:

```sh
docker build --target dev_python -t nomad-fair-typecheck .
docker run --rm -v "$PWD:/repo" -w /repo nomad-fair-typecheck ty check --python /usr/local/bin/python nomad tests
```

When fixing a baselined finding, first run the ordinary check to catch any new
findings. Then rerun it in the same environment with `--update-baseline` and
review the JSON diff to ensure it removes only resolved findings. Do not refresh
the baseline to silence regressions. When upgrading ty or the pinned
dependencies, review any baseline changes explicitly.
