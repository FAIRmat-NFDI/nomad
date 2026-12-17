# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from rdflib import RDF, RDFS, XSD, BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCAT, FOAF
from rdflib.namespace import DCTERMS as DCT

from nomad.app.dcat.main import app
from nomad.app.dcat.mapping import VCARD, Mapping
from nomad.config import config
from nomad.datamodel import Dataset
from nomad.datamodel.results import Material, Results
from nomad.processing import Upload
from nomad.utils.exampledata import ExampleData
from tests.paths import TEST_DATA_DIR

SH = Namespace('http://www.w3.org/ns/shacl#')

_SHAPE_ANNOTATIONS = {SH.path, SH.severity, RDF.type, RDFS.label, RDFS.comment}
_NODE_KINDS = {
    SH.Literal: Literal,
    SH.IRI: URIRef,
    SH.BlankNodeOrIRI: (BNode, URIRef),
}
_DATE_TYPES = {XSD.date, XSD.dateTime, XSD.gYear, XSD.gYearMonth}


@pytest.fixture(scope='session')
def api(monkeysession):
    return TestClient(app, base_url='http://testserver/')


def create_dataset(**kwargs):
    dataset = Dataset(
        dataset_create_time=datetime.now(),
        dataset_modified_time=datetime.now(),
        **kwargs,
    )
    dataset.m_get_annotations('mongo').save()
    return dataset


@pytest.fixture(scope='module')
def data(user1, user2, elastic_module, mongo_module):
    example_attrs = dict(
        entry_id='test-id',
        upload_id='upload-id',
        last_processing_time=datetime.now(),
        entry_coauthors=[user2],
        datasets=[
            create_dataset(
                dataset_id='dataset_1',
                user_id=user1.user_id,
                dataset_name='test dataset 1',
                dataset_type='owned',
                doi='TEST/DOI',
            ),
            create_dataset(
                dataset_id='dataset_2',
                user_id=user1.user_id,
                dataset_name='test dataset 2',
                dataset_type='owned',
            ),
        ],
        entry_name='test entry',
        comment='this is an entry comment',
        references=['https://doi.org/10.1000/test', 'not a url', 'https://a b.org'],
    )

    data = ExampleData(main_author=user1)
    data.create_upload(
        upload_id='upload-id',
        upload_create_time=datetime(2000, 1, 1),
        publish_time=datetime(2000, 2, 1),
        published=True,
        embargo_length=0,
        description='An upload description',
    )
    archive = data.create_entry(**example_attrs)
    archive.m_create(Results).m_create(Material).chemical_formula_descriptive = 'H2O'

    example_attrs.pop('comment')
    for i in range(1, 11):
        example_attrs.update(
            entry_id=f'test-id-{i}', last_processing_time=datetime(2020, 1, i)
        )
        data.create_entry(**example_attrs)

    data.save(with_files=False)

    return data


@pytest.fixture(scope='module')
def example_entry(data):
    return data.entries['test-id']


def test_mapping(example_entry):
    mapping = Mapping()
    mapping.map_entry(example_entry)
    assert mapping.g is not None


def test_get_dataset(api, example_entry):
    entry_id = 'test-id'
    rv = api.get(f'/datasets/{entry_id}')
    assert rv.status_code == 200


@pytest.fixture(scope='module')
def dataset_graph(api, example_entry):
    rv = api.get('/datasets/test-id?format=turtle')
    assert rv.status_code == 200
    return Graph().parse(data=rv.content, format='turtle')


def test_dataset_access_urls(dataset_graph):
    distributions = set(dataset_graph.objects(predicate=DCAT.distribution))
    assert len(distributions) == 3  # metadata, archive, and raw files

    access_urls = [
        str(dataset_graph.value(distribution, DCAT.accessURL))
        for distribution in distributions
    ]
    assert all(access_url.startswith('http') for access_url in access_urls)
    assert len(set(access_urls)) == 3
    assert not list(dataset_graph.triples((None, DCT.accessURL, None)))


def test_distribution_metadata(dataset_graph):
    file_types = 'http://publications.europa.eu/resource/authority/file-type'
    entry_url = f'{config.api_url()}/v1/entries/test-id'
    distributions = {
        str(dataset_graph.value(node, DCAT.accessURL)): (
            dataset_graph.value(node, DCT['format']),
            dataset_graph.value(node, DCAT.downloadURL),
        )
        for node in dataset_graph.subjects(RDF.type, DCAT.Distribution)
    }
    json, zip = URIRef(f'{file_types}/JSON'), URIRef(f'{file_types}/ZIP')
    assert distributions == {
        entry_url: (json, None),
        f'{entry_url}/archive/download': (
            json,
            URIRef(f'{entry_url}/archive/download'),
        ),
        f'{entry_url}/raw': (zip, URIRef(f'{entry_url}/raw')),
    }
    for node in dataset_graph.subjects(RDF.type, DCAT.Distribution):
        assert dataset_graph.value(node, DCT.description) is not None


def test_dataset_publisher_and_release_date(dataset_graph):
    dataset = next(dataset_graph.subjects(RDF.type, DCAT.Dataset))
    publisher = dataset_graph.value(dataset, DCT.publisher)
    assert (publisher, RDF.type, FOAF.Organization) in dataset_graph
    assert len(list(dataset_graph.objects(dataset, DCT.creator))) == 2

    issued = dataset_graph.value(dataset, DCT.issued).toPython()
    assert issued.replace(tzinfo=None) == datetime(2000, 2, 1)


def test_dataset_references(dataset_graph):
    dataset = next(dataset_graph.subjects(RDF.type, DCAT.Dataset))
    assert set(dataset_graph.objects(dataset, DCT.relation)) == {
        URIRef('https://doi.org/10.1000/test')
    }


def test_dataset_landing_page(dataset_graph):
    dataset = next(dataset_graph.subjects(RDF.type, DCAT.Dataset))
    assert dataset_graph.value(dataset, DCAT.landingPage) == URIRef(
        f'{config.services.base_url(True)}/projects/upload-id/entries/test-id'
    )


def test_dataset_has_no_personal_email(dataset_graph):
    assert not list(dataset_graph.triples((None, FOAF.mbox, None)))
    assert set(dataset_graph.objects(predicate=VCARD.hasEmail)) == {
        URIRef(f'mailto:{config.meta.maintainer_email}')
    }


def test_dataset_license(dataset_graph):
    dataset = next(dataset_graph.subjects(RDF.type, DCAT.Dataset))
    assert dataset_graph.value(dataset, DCT.license) == URIRef(
        'https://creativecommons.org/licenses/by/4.0/legalcode'
    )


def test_dataset_title_and_keyword(dataset_graph):
    dataset = next(dataset_graph.subjects(RDF.type, DCAT.Dataset))
    assert dataset_graph.value(dataset, DCT.title) == Literal('test entry')
    assert dataset_graph.value(dataset, DCAT.keyword) == Literal('H2O')
    assert dataset_graph.value(dataset, DCT.description) == Literal(
        'this is an entry comment'
    )


def test_dataset_without_optional_metadata(example_entry):
    mapping = Mapping()
    dataset = mapping.map_entry(
        dict(
            entry_id='minimal-id',
            upload_id='upload-id',
            upload_create_time='2020-01-01T00:00:00+00:00',
            last_processing_time='2020-01-01T00:00:00+00:00',
        ),
        slim=True,
    )
    assert mapping.g.value(dataset, DCT.title) == Literal('minimal-id')
    assert mapping.g.value(dataset, DCT.description) == Literal('NOMAD entry')
    assert mapping.g.value(dataset, DCAT.keyword) is None


def _violates(graph: Graph, constraint, parameter, values: list) -> bool:
    if constraint == SH.minCount:
        return len(values) < int(parameter)
    if constraint == SH.maxCount:
        return len(values) > int(parameter)
    if not values:
        return False
    if constraint == SH.nodeKind:
        return not all(isinstance(value, _NODE_KINDS[parameter]) for value in values)
    if constraint == SH['class']:
        return not all((value, RDF.type, parameter) in graph for value in values)
    if constraint in (SH.node, SH.shape) and parameter.endswith(
        '#DateOrDateTimeDataType_Shape'
    ):
        return not all(
            isinstance(value, Literal) and value.datatype in _DATE_TYPES
            for value in values
        )
    raise NotImplementedError(f'{constraint} {parameter}')


def find_violations(graph: Graph) -> list[str]:
    """Returns a description of each DCAT-AP 3.0.1 violation in the graph.

    The shapes in `tests/data/dcat` are unmodified copies from
    https://github.com/SEMICeu/DCAT-AP/tree/master/releases/3.0.1/html/shacl.
    Only the SHACL constraints that apply to the NOMAD output are implemented.
    Any other constraint raises an error, so that it cannot be missed.
    `pyshacl` is an alternative that implements all of SHACL.
    """
    shapes = Graph()
    for path in sorted((TEST_DATA_DIR / 'dcat').glob('*.ttl')):
        shapes.parse(str(path), format='turtle')

    violations = set()
    for shape, target_class in shapes.subject_objects(SH.targetClass):
        for node in graph.subjects(RDF.type, target_class):
            for property_shape in shapes.objects(shape, SH.property):
                path = shapes.value(property_shape, SH.path)
                values = list(graph.objects(node, path))
                for constraint, parameter in shapes.predicate_objects(property_shape):
                    if constraint in _SHAPE_ANNOTATIONS:
                        continue
                    if _violates(graph, constraint, parameter, values):
                        violations.add(
                            f'{target_class} {path}: {constraint} {parameter}'
                        )
    return sorted(violations)


@pytest.mark.parametrize(
    'path', ['/datasets/test-id', '/catalog/'], ids=['dataset', 'catalog']
)
def test_dcat_ap_shapes(api, data, path):
    rv = api.get(f'{path}?format=turtle')
    assert rv.status_code == 200
    graph = Graph().parse(data=rv.content, format='turtle')
    assert list(graph.subjects(RDF.type, DCAT.Dataset))
    assert find_violations(graph) == []


def test_catalog_metadata(api, data):
    rv = api.get('/catalog/?format=turtle&modified_since=2020-01-07&after=test-id-3')
    assert rv.status_code == 200
    graph = Graph().parse(data=rv.content, format='turtle')
    catalog = next(graph.subjects(RDF.type, DCAT.Catalog))

    assert graph.value(catalog, DCT.license) == URIRef(
        'https://creativecommons.org/licenses/by/4.0/legalcode'
    )
    assert graph.value(catalog, DCAT.themeTaxonomy) is not None

    # `test-id` has the latest processing time, but is not on this page.
    latest = data.entries['test-id']['last_processing_time']
    modified = graph.value(catalog, DCT.modified).toPython()
    assert modified.date() == latest.date()


def test_catalog_service(api, data):
    rv = api.get('/catalog/?format=turtle')
    assert rv.status_code == 200
    graph = Graph().parse(data=rv.content, format='turtle')

    catalog = next(graph.subjects(RDF.type, DCAT.Catalog))
    (service,) = graph.objects(catalog, DCAT.service)
    assert (service, RDF.type, DCAT.DataService) in graph

    api_url = f'{config.api_url()}/v1'
    assert graph.value(service, DCAT.endpointURL) == URIRef(api_url)
    assert graph.value(service, DCAT.endpointDescription) == URIRef(
        f'{api_url}/openapi.json'
    )
    for predicate in (
        DCT.title,
        DCT.description,
        DCT.publisher,
        DCAT.contactPoint,
        DCAT.keyword,
        DCAT.theme,
    ):
        assert graph.value(service, predicate) is not None

    served_datasets = set(graph.objects(service, DCAT.servesDataset))
    assert served_datasets
    assert served_datasets == set(graph.objects(catalog, DCAT.dataset))


@pytest.mark.parametrize(
    'comment,upload_description,expected',
    [
        ('A comment', 'An upload description', 'A comment'),
        (None, 'An upload description', 'An upload description'),
        (' ', 'An upload description', 'An upload description'),
        (None, None, 'VASP entry in NOMAD for H2O'),
    ],
)
def test_description(comment, upload_description, expected):
    entry = dict(comment=comment, description=upload_description, entry_type='VASP')
    assert Mapping().get_description(entry, 'H2O') == expected


def test_upload_description_from_search(api, example_entry):
    rv = api.get('/datasets/test-id-1?format=turtle')
    graph = Graph().parse(data=rv.content, format='turtle')
    dataset = next(graph.subjects(RDF.type, DCAT.Dataset))
    assert graph.value(dataset, DCT.description) == Literal('An upload description')


def test_license_from_upload(example_entry):
    upload = Upload.objects(upload_id='upload-id').first()  # type: ignore
    original_license = upload.license
    upload.license = 'Custom license'
    upload.save()
    try:
        mapping = Mapping()
        license = mapping.map_license(mapping.get_license_name('upload-id'))
        assert (license, RDF.type, DCT.LicenseDocument) in mapping.g
        assert mapping.g.value(license, RDFS.label) == Literal('Custom license')
    finally:
        upload.license = original_license
        upload.save()


@pytest.mark.parametrize(
    'after,modified_since,expected_entry_ids',
    [
        (
            None,
            None,
            {
                'test-id',
                'test-id-1',
                'test-id-10',
                'test-id-2',
                'test-id-3',
                'test-id-4',
                'test-id-5',
                'test-id-6',
                'test-id-7',
                'test-id-8',
            },
        ),
        (
            None,
            '2020-01-07',
            {'test-id', 'test-id-7', 'test-id-8', 'test-id-9', 'test-id-10'},
        ),
        (
            'test-id-3',
            '2020-01-07',
            {'test-id-7', 'test-id-8', 'test-id-9'},
        ),
    ],
)
def test_get_catalog(api, data, after, modified_since, expected_entry_ids):
    url = '/catalog/?format=turtle'
    if after is not None:
        url += '&after=' + after
    if modified_since is not None:
        url += '&modified_since=' + modified_since

    rv = api.get(url)
    assert rv.status_code == 200

    graph = Graph().parse(data=rv.content, format='turtle')
    entry_ids = {
        str(graph.value(dataset, DCT.identifier))
        for dataset in graph.objects(predicate=DCAT.dataset)
    }
    assert entry_ids == expected_entry_ids
