# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import matid.symmetry.symmetryanalyzer  # pylint: disable=import-error
import matid.utils.segfault_protect  # pylint: disable=import-error


# A patch for segfault protection (internally used for spglib calls).
# We basically disable the protection. The multiprocessing based original protection.
# somehow interferes with the celery work infrastructure and leads to a deadlock. Its a TODO.
# It also seems to deadlock without celery .. just not working consistently.
def segfault_protect_patch(f, *args, **kwargs):
    return f(*args, **kwargs)


matid.symmetry.symmetryanalyzer.segfault_protect = segfault_protect_patch
matid.utils.segfault_protect.segfault_protect = segfault_protect_patch
