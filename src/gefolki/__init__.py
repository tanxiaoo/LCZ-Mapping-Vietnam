"""GeFolki optical-flow co-registration (A. Plyer, ONERA; https://github.com/aplyer/gefolki).
Copied unchanged (imports made package-relative) from the copy used by the original co-registration notebooks:
Research/PRISMA_S2_Processing_<city>/python/ (adapthist, algorithm, folki, primitive, pyramid, rank, tools).
Use: from src.gefolki import EFolki, wrapData"""
from .algorithm import EFolki
from .tools import wrapData
