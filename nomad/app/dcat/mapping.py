# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import re
from typing import NamedTuple

from rdflib import RDF, BNode, Graph, Literal, URIRef
from rdflib.namespace import DCAT, FOAF, RDF, RDFS, SKOS, XSD, Namespace
from rdflib.namespace import DCTERMS as DCT

from nomad.config import config
from nomad.datacite import generate_project_target_url
from nomad.datamodel import User
from nomad.processing import Upload

from .common import url

VCARD = Namespace('http://www.w3.org/2006/vcard/ns#')
HYDRA = Namespace('http://www.w3.org/ns/hydra/core#')

LICENSE_URLS = {
    'CC BY 4.0': 'https://creativecommons.org/licenses/by/4.0/legalcode',
}

# License of the catalog metadata. Each project could have its own independent license for the data.
CATALOG_LICENSE = 'CC BY 4.0'

# DCAT-AP requires languages from the EU Vocabularies.
LANGUAGES = {
    'en': 'http://publications.europa.eu/resource/authority/language/ENG',
}

# DCAT-AP requires file types from the EU Vocabularies.
FILE_TYPES = {
    'json': 'http://publications.europa.eu/resource/authority/file-type/JSON',
    'zip': 'http://publications.europa.eu/resource/authority/file-type/ZIP',
}

# DCAT-AP requires at least one theme from the EU Vocabularies.
THEME_SCHEME_URL = 'http://publications.europa.eu/resource/authority/data-theme'
THEME_SCHEME_TITLE = 'Data theme'
THEME_URL = 'http://publications.europa.eu/resource/authority/data-theme/TECH'
THEME_LABEL = 'Science and technology'

# DCAT-AP requires access rights from the EU Vocabularies.
PUBLIC_ACCESS_URL = (
    'http://publications.europa.eu/resource/authority/access-right/PUBLIC'
)

SERVICE_DESCRIPTION = (
    'Programming interface to search, read, and download materials science data '
    'and metadata in NOMAD.'
)
SERVICE_KEYWORDS = ('materials science', 'FAIR data')

# HTTP(S) URLs without the characters that RDF does not allow in an IRI.
_URL_PATTERN = re.compile(r'https?://[^\s<>"{}|\\^`]+')


class DistributionKind(NamedTuple):
    """A form in which the NOMAD API provides an entry."""

    title_suffix: str
    description: str
    path: str
    file_type: str
    is_download: bool


DISTRIBUTIONS = (
    DistributionKind(
        title_suffix='metadata',
        description='The metadata of the entry in the NOMAD search index.',
        path='',
        file_type='json',
        is_download=False,
    ),
    DistributionKind(
        title_suffix='archive',
        description='The processed data of the entry in the NOMAD archive format.',
        path='/archive/download',
        file_type='json',
        is_download=True,
    ),
    DistributionKind(
        title_suffix='raw_files',
        description='The raw files of the entry, as provided by the authors.',
        path='/raw',
        file_type='zip',
        is_download=True,
    ),
)


def get_optional_entry_prop(entry, name):
    """Returns the value at the dotted path `name`, or None if it does not exist."""
    try:
        value = entry
        segments = name.split('.')
        for segment in segments:
            value = value[segment]

        return value
    except (KeyError, AttributeError, TypeError):
        return None


def date_time_literal(value) -> Literal:
    """Returns an `xsd:dateTime` literal for a datetime or an ISO 8601 string."""
    return Literal(value, datatype=XSD.dateTime)


class Mapping:
    def __init__(self):
        self.g = Graph()
        self.g.bind('rdf', RDF)
        self.g.bind('dcat', DCAT)
        self.g.bind('dct', DCT)
        self.g.bind('vcard', VCARD)
        self.g.bind('foaf', FOAF)
        self.g.bind('hydra', HYDRA)
        self.g.bind('skos', SKOS)

        self.persons = {}
        self.licenses: dict[str, URIRef | BNode] = {}
        self.uploads: dict[str, Upload | None] = {}
        self.publisher: URIRef | BNode | None = None
        self.contact: BNode | None = None

    def map_resource(self, uri: str, rdf_type: URIRef) -> URIRef:
        """Returns the node for `uri` and declares its type."""
        resource = URIRef(uri)
        self.g.add((resource, RDF.type, rdf_type))
        return resource

    def get_upload(self, upload_id: str) -> Upload | None:
        """Returns the upload with its license, or None if it does not exist.

        The search index does not contain the license. Each upload is read from
        MongoDB once.
        """
        if upload_id not in self.uploads:
            self.uploads[upload_id] = (
                Upload.objects(upload_id=upload_id).only('license').first()  # type: ignore
            )
        return self.uploads[upload_id]

    def get_license_name(self, upload_id: str) -> str:
        """Returns the license name of an upload, or the default license."""
        upload = self.get_upload(upload_id)
        return (upload.license if upload else None) or Upload.license.default

    def map_license(self, name: str) -> URIRef | BNode:
        """Returns the license resource for a license name.

        Unknown license names become a labelled `dct:LicenseDocument` node.
        """
        license = self.licenses.get(name)
        if license is not None:
            return license

        license_url = LICENSE_URLS.get(name)
        if license_url is not None:
            license = self.map_resource(license_url, DCT.LicenseDocument)
        else:
            license = BNode()
            self.g.add((license, RDF.type, DCT.LicenseDocument))
            self.g.add((license, RDFS.label, Literal(name)))

        self.licenses[name] = license
        return license

    def map_catalog(
        self,
        entries,
        total: int,
        after: str | None,
        modified_since,
        slim=True,
        modified=None,
    ):
        """Adds one page of the catalog.

        `modified` is the time of the latest change of any entry in the catalog. The
        entries of a page are not sufficient to determine it.
        """

        def uri_ref(after):
            kwargs = dict()
            if after is not None:
                kwargs['after'] = after
            if modified_since is not None:
                kwargs['modified_since'] = modified_since.strftime('%Y-%m-%d')
            return URIRef(url('catalog', **kwargs))

        after = after.strip() if after else None

        catalog = uri_ref(after=None)
        self.g.add((catalog, RDF.type, DCAT.Catalog))
        self.g.add(
            (
                catalog,
                DCT.title,
                Literal(f'NOMAD data catalog ({config.meta.deployment})'),
            )
        )
        self.g.add(
            (
                catalog,
                DCT.description,
                Literal(' '.join(config.meta.description.split())),
            )
        )
        self.g.add((catalog, DCT.publisher, self.map_publisher()))
        self.g.add(
            (
                catalog,
                DCT.language,
                self.map_resource(LANGUAGES['en'], DCT.LinguisticSystem),
            )
        )
        self.g.add(
            (
                catalog,
                FOAF.homepage,
                self.map_resource(config.gui_url(), FOAF.Document),
            )
        )
        self.g.add((catalog, DCT.license, self.map_license(CATALOG_LICENSE)))
        self.g.add((catalog, DCAT.themeTaxonomy, self.map_theme_scheme()))
        if modified is not None:
            self.g.add((catalog, DCT.modified, date_time_literal(modified)))

        service = self.map_service()
        self.g.add((catalog, DCAT.service, service))

        last_entry = None
        for entry in entries:
            dataset = self.map_entry(entry, slim=slim)
            self.g.add((catalog, DCAT.dataset, dataset))
            self.g.add((service, DCAT.servesDataset, dataset))
            last_entry = entry

        hydra_collection = uri_ref(after)
        self.g.add((hydra_collection, RDF.type, HYDRA.Collection))
        self.g.add((hydra_collection, HYDRA.totalItems, Literal(total)))
        self.g.add((hydra_collection, HYDRA.first, uri_ref('')))
        if last_entry is not None:
            self.g.add((hydra_collection, HYDRA.next, uri_ref(last_entry['entry_id'])))

        self.g.add((hydra_collection, RDF.type, HYDRA.collection))

    def map_service(self) -> URIRef:
        """Returns the data service that describes the NOMAD API.

        The URI is a fragment of the catalog URL, because the catalog contains the
        description of the service. The caller adds the datasets that it serves.
        """
        api_url = f'{config.api_url()}/v1'
        service = self.map_resource(f'{url("catalog")}#nomad-api', DCAT.DataService)

        for predicate, value in (
            (DCT.title, Literal(f'NOMAD API ({config.meta.deployment})')),
            (DCT.description, Literal(SERVICE_DESCRIPTION)),
            (DCAT.endpointURL, URIRef(api_url)),
            (DCAT.endpointDescription, URIRef(f'{api_url}/openapi.json')),
            (
                FOAF.page,
                self.map_resource(f'{api_url}/extensions/docs', FOAF.Document),
            ),
            (
                DCT['format'],
                self.map_resource(FILE_TYPES['json'], DCT.MediaTypeOrExtent),
            ),
            (DCT.publisher, self.map_publisher()),
            (DCAT.contactPoint, self.map_contact()),
            (DCAT.theme, self.map_theme()),
            *((DCAT.keyword, Literal(keyword)) for keyword in SERVICE_KEYWORDS),
        ):
            self.g.add((service, predicate, value))

        return service

    def map_theme(self) -> URIRef:
        """Returns the EU data theme for all NOMAD data."""
        theme = self.map_resource(THEME_URL, SKOS.Concept)
        self.g.add((theme, SKOS.inScheme, self.map_theme_scheme()))
        self.g.add((theme, SKOS.prefLabel, Literal(THEME_LABEL, lang='en')))
        return theme

    def map_theme_scheme(self) -> URIRef:
        """Returns the EU vocabulary that contains the data themes."""
        scheme = self.map_resource(THEME_SCHEME_URL, SKOS.ConceptScheme)
        self.g.add((scheme, DCT.title, Literal(THEME_SCHEME_TITLE, lang='en')))
        return scheme

    def map_entry(self, entry: dict, slim=False):
        dataset = URIRef(url('datasets', entry['entry_id']))

        self.g.add((dataset, RDF.type, DCAT.Dataset))
        self.g.add((dataset, DCT.identifier, Literal(entry['entry_id'])))
        issued = (
            get_optional_entry_prop(entry, 'publish_time')
            or entry['upload_create_time']
        )
        self.g.add((dataset, DCT.issued, date_time_literal(issued)))
        self.g.add(
            (dataset, DCT.modified, date_time_literal(entry['last_processing_time']))
        )

        title = get_optional_entry_prop(entry, 'entry_name') or entry['entry_id']
        formula = get_optional_entry_prop(
            entry, 'results.material.chemical_formula_descriptive'
        )
        self.g.add((dataset, DCT.title, Literal(title)))
        if formula:
            self.g.add((dataset, DCAT.keyword, Literal(formula)))

        description = self.get_description(entry, formula)
        self.g.add((dataset, DCT.description, Literal(description)))

        if slim:
            return dataset

        self.g.add(
            (
                dataset,
                DCAT.landingPage,
                self.map_resource(
                    f'{generate_project_target_url(entry["upload_id"])}'
                    f'/entries/{entry["entry_id"]}',
                    FOAF.Document,
                ),
            )
        )

        license = self.map_license(self.get_license_name(entry['upload_id']))
        self.g.add((dataset, DCT.license, license))
        self.g.add((dataset, DCAT.theme, self.map_theme()))
        self.g.add(
            (
                dataset,
                DCT.accessRights,
                self.map_resource(PUBLIC_ACCESS_URL, DCT.RightsStatement),
            )
        )
        for reference in get_optional_entry_prop(entry, 'references') or []:
            if _URL_PATTERN.fullmatch(reference):
                self.g.add((dataset, DCT.relation, URIRef(reference)))

        self.g.add(
            (
                dataset,
                DCT.language,
                self.map_resource(LANGUAGES['en'], DCT.LinguisticSystem),
            )
        )

        self.g.add((dataset, DCT.publisher, self.map_publisher()))
        try:
            for author in entry['authors']:
                self.g.add((dataset, DCT.creator, self.map_user(author['user_id'])))
        except (KeyError, AttributeError):
            pass
        self.g.add((dataset, DCAT.contactPoint, self.map_contact()))

        for kind in DISTRIBUTIONS:
            distribution = self.map_distribution(entry['entry_id'], kind, license)
            self.g.add((dataset, DCAT.distribution, distribution))

        return dataset

    def get_description(self, entry: dict, formula: str | None) -> str:
        """Returns the entry comment, the upload description, or a generated text.

        The `description` in the entry metadata is the description of the upload.
        DCAT-AP requires a description, but both user-provided texts are optional.
        """
        for name in ('comment', 'description'):
            text = get_optional_entry_prop(entry, name)
            if text and text.strip():
                return text

        entry_type = get_optional_entry_prop(entry, 'entry_type')
        description = f'{entry_type} entry in NOMAD' if entry_type else 'NOMAD entry'
        return f'{description} for {formula}' if formula else description

    def map_user(self, user_id: str):
        person = self.persons.get(user_id)
        if person is not None:
            return person

        user = User.get(user_id=user_id)
        if user is None:
            raise RuntimeError('Failed to resolve user')

        person = BNode()

        self.g.add((person, RDF.type, FOAF.Person))
        self.g.add((person, RDF.type, FOAF.Agent))
        self.g.add((person, FOAF.name, Literal(user.name)))
        self.g.add((person, FOAF.givenName, Literal(user.first_name)))
        self.g.add((person, FOAF.familyName, Literal(user.last_name)))
        self.g.add((person, FOAF.nick, Literal(user.username)))

        self.persons[user.user_id] = person

        return person

    def map_publisher(self) -> URIRef | BNode:
        """Returns the organization that publishes the catalog and its datasets.

        This is the configured DataCite publisher. Deployments without one are
        represented by their deployment name.
        """
        if self.publisher is not None:
            return self.publisher

        publisher = config.datacite.publisher
        if publisher is not None:
            name = publisher.name
            identifier = publisher.publisher_identifier
            is_uri = identifier.startswith(('http://', 'https://'))
            self.publisher = URIRef(identifier) if is_uri else BNode()
        else:
            name = config.meta.deployment
            self.publisher = BNode()

        self.g.add((self.publisher, RDF.type, FOAF.Organization))
        self.g.add((self.publisher, RDF.type, FOAF.Agent))
        self.g.add((self.publisher, FOAF.name, Literal(name)))

        return self.publisher

    def map_contact(self) -> BNode:
        """Returns the contact point of the deployment, without personal data."""
        if self.contact is not None:
            return self.contact

        self.contact = BNode()
        self.g.add((self.contact, RDF.type, VCARD.Organization))
        self.g.add((self.contact, RDF.type, VCARD.Kind))
        self.g.add(
            (
                self.contact,
                VCARD.fn,
                Literal(f'NOMAD support ({config.meta.deployment})'),
            )
        )
        self.g.add(
            (
                self.contact,
                VCARD.hasEmail,
                URIRef(f'mailto:{config.meta.maintainer_email}'),
            )
        )

        return self.contact

    def map_distribution(
        self, entry_id: str, kind: DistributionKind, license: URIRef | BNode
    ) -> BNode:
        """Returns the distribution of an entry in the given form."""
        access_url = URIRef(f'{config.api_url()}/v1/entries/{entry_id}{kind.path}')
        media_type = (
            f'https://www.iana.org/assignments/media-types/application/{kind.file_type}'
        )

        distribution = BNode()
        for predicate, value in (
            (RDF.type, DCAT.Distribution),
            (DCT.title, Literal(f'{entry_id}_{kind.title_suffix}')),
            (DCT.description, Literal(kind.description)),
            (DCAT.accessURL, access_url),
            (DCAT.mediaType, self.map_resource(media_type, DCT.MediaType)),
            (
                DCT['format'],
                self.map_resource(FILE_TYPES[kind.file_type], DCT.MediaTypeOrExtent),
            ),
            (DCT.license, license),
        ):
            self.g.add((distribution, predicate, value))
        if kind.is_download:
            self.g.add((distribution, DCAT.downloadURL, access_url))

        return distribution
