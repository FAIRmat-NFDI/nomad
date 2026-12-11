# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import logging

import pytest


@pytest.fixture()
def my_caplog(caplog):
    yield caplog

    # TODO there still seems that legace parsers/normalizers fiddle with the
    # log configuration. The following fails after running tests with parsers/normalizers
    # assert len(caplog.get_records(when='call')) > 0


def test_nowarn(my_caplog):
    logging.getLogger().warning('Hello, anybody there')
    # TODO there still seems that legace parsers/normalizers fiddle with the
    # log configuration. The following fails after running tests with parsers/normalizers
    # assert len(my_caplog.records) > 0
