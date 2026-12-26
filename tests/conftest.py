# Copyright (c) 2026 Esad Kopru (https://github.com/efkopru/nearmap-building-footprints). Copies must keep this notice.
# SPDX-License-Identifier: MIT
"""Mirror nbf's isolated wheel environment; never change machine settings."""
import os
for variable in ("PROJ_LIB", "PROJ_DATA", "GDAL_DATA"):
    os.environ.pop(variable, None)
