#!/bin/sh

# For now we exclude the following dependencies, because they import an older version
# of nomad-lab causing inevitable conflicts.
#    dependencies/parsers/atomistic/pyproject.toml \
#    dependencies/parsers/database/pyproject.toml \
#    dependencies/parsers/electronic/pyproject.toml \
#    dependencies/parsers/workflow/pyproject.toml \

set -e

working_dir=$(pwd)
project_dir=$(dirname $(dirname $(realpath $0)))

cd $project_dir

# Compile requirements for a production installation
uv pip compile -U --universal -p 3.11 --annotation-style=line \
    --extra=infrastructure \
    --output-file=requirements.txt \
    pyproject.toml

# Compile requirements for a dev installation
uv pip compile -U --universal -p 3.11 --annotation-style=line \
    --extra=dev --extra=infrastructure \
    --output-file=requirements-dev.txt \
    requirements.txt \
    pyproject.toml

# Compile requirements for the CI installation.
# The plugins depend on the released nomad-lab, which up to 2.0.x requires msglc.
# nomad-lab now uses nomad-ext instead, so msglc is left out to make CI fail on any
# remaining msglc import. Remove --no-emit-package once the released nomad-lab no
# longer requires msglc.
uv pip compile --universal -p 3.11 --annotation-style=line \
    --output-file=requirements-plugins.txt \
    --unsafe-package nomad-lab \
    --no-emit-package msglc \
    -c requirements-dev.txt \
    test_plugins.txt
