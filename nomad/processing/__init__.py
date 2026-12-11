# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""
Processing comprises everything that is necessary to take an uploaded user file,
processes it, and store all necessary data for *repository*, *archive*, and potential
future services.

Processing is build on top of *celery* (http://www.celeryproject.org/) and
*mongodb* (http://www.mongodb.org).
Celery provides a task-based programming model for distributed computing. It uses
a broker, e.g. a distributed task queue like *RabbitMQ* to distribute tasks. We
use mongodb to store the current state of processing in :class:`Upload` and
:class:`Entry` documents. This combination allows us to easily distribute
processing work while having the processing state, i.e. (intermediate) results,
always available.

This module is structured into our *celery app* and abstract process base class
:class:`Proc` (``base.py``), and the concrete processing classes
:class:`Upload` and :class:`Entry` (``data.py``).

This module does not contain the functions to do the actual work. Those are encapsulated
in :py:mod:`nomad.files`, :py:mod:`nomad.repo`, :py:mod:`nomad.users`,
:py:mod:`nomad.parsing`, and :py:mod:`nomad.normalizing`.

Refer to http://www.celeryproject.org/ to learn about celery apps and workers. The
nomad celery app uses a *RabbitMQ* broker. We use celery to distribute processing load
in a cluster.

We use an abstract processing base class and document (:class:`Proc`) that provides all
necessary functions to execute a process as a series of potentially distributed steps. In
addition the processing state is persisted in mongodb using *mongoengine*. Instead of
exchanging serialized state between celery tasks, we use the mongodb documents to
exchange data. Therefore, the mongodb always contains the latest processing state.
We also don't have to deal with celery result backends and synchronizing with them.

.. autoclass:: nomad.processing.base.Proc

There are two concrete processes :class:`Upload` and :class: `Entry`. Instances of both
classes do represent the processing state, as well as the respective entity.

.. autoclass:: nomad.processing.data.Upload
    :members:
.. autoclass:: nomad.processing.data.Entry
    :members:
"""

from nomad.processing.base import (
    InvalidId,
    ProcNotRegistered,
    ProcessStatus,
    ProcessAlreadyRunning,
)
from nomad.processing.data import Upload, Entry, MetadataEditRequestHandler
