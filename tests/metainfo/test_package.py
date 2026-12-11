# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from nomad.metainfo import MSection, Package
from nomad.mongo.package import PackageDefinition

m_package = Package(aliases=['nomad.datamodel.test_package'])


class SectionForTest(MSection):
    pass


def test_package_registry():
    assert m_package.name == 'tests.metainfo.test_package'
    assert m_package.aliases == ['nomad.datamodel.test_package']
    assert Package.registry['tests.metainfo.test_package'] is m_package
    assert Package.registry['nomad.datamodel.test_package'] is m_package


def test_resolve():
    json_obj = dict(m_def='tests.metainfo.test_package.SectionForTest')
    metainfo_obj = MSection.from_dict(json_obj)
    assert metainfo_obj.m_def is SectionForTest.m_def


def test_resolve_with_alias():
    json_obj = dict(m_def='nomad.datamodel.test_package.SectionForTest')
    metainfo_obj = MSection.from_dict(json_obj)
    assert metainfo_obj.m_def is SectionForTest.m_def


m_package.__init_metainfo__()


def test_package_mongo(mongo_function_with_indexed_def):
    for package in Package.registry.values():
        if not package.name.startswith('tests.'):
            assert PackageDefinition.has_package(package.definition_id)
