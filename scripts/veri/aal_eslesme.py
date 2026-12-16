"""Which AAL regions stand for which Mozaik populations.

The atlas is a human diffusion-MRI parcellation with 90 cortical and
subcortical regions (AAL, ROI_MNI_v4). Mozaik's populations are smaller than
these regions: the amygdala is one AAL region but two Mozaik populations
(basolateral and central), and the thalamus is one region but two populations
(sensory and motor relay). So one atlas region can stand for several
populations; the atlas then gives all of them the same prior and the
literature wiring keeps them apart.

Populations with no entry here have no counterpart in this atlas, either
because the parcellation does not resolve them (ventral striatum, ventral
pallidum, subthalamic nucleus, intercalated cells) or because they are
brainstem and hypothalamic nuclei the atlas leaves out entirely (VTA, locus
coeruleus, raphe, habenula, RMTg, pedunculopontine nucleus, paraventricular
nucleus, inferior olive, basal forebrain) or cerebellum (the 90-region
version drops the cerebellar parcels). Those keep their literature values.

A name that ends in _0, _1 ... is a channel of the same population and takes
the entry of its base name; _FS and _FSI are the local interneurons of their
population and are not wired from the atlas.
"""

# Mozaik population -> the AAL labels that stand for it. A label with no
# _L/_R suffix means both hemispheres.
ESLESME = {
    "PFC": ("Frontal_Sup", "Frontal_Mid", "Frontal_Sup_Medial"),
    "IL": ("Frontal_Med_Orb", "Rectus"),
    "rIFG": ("Frontal_Inf_Tri_R", "Frontal_Inf_Oper_R"),
    "ACC": ("Cingulum_Ant",),
    "AI": ("Insula",),
    "M1": ("Precentral", "Supp_Motor_Area"),
    "S1": ("Postcentral",),
    "A1": ("Heschl",),
    "STS": ("Temporal_Sup", "Temporal_Mid"),
    "HPC_CA3": ("Hippocampus",),
    "HPC_time": ("Hippocampus", "ParaHippocampal"),
    "BLA": ("Amygdala",),
    "CeA": ("Amygdala",),
    "STR_D1": ("Caudate", "Putamen"),
    "STR_D2": ("Caudate", "Putamen"),
    "GPe": ("Pallidum",),
    "GPi": ("Pallidum",),
    "TH_sens": ("Thalamus",),
    "TH_mot": ("Thalamus",),
    "MGN": ("Thalamus",),
}

# Populations the atlas cannot speak for, written out so that the table's
# reader can see the gap rather than guess at it.
YOK = (
    "VS", "VP", "STN", "ITC", "VTA_DA", "VTA_GABA", "LHb", "RMTg", "LC",
    "DRN", "PPN", "BF", "LH", "PVN", "EP_hb", "IO", "GPe_A", "Rahatlama",
    "CB_GrC", "CB_PC", "CB_DCN", "TH_noc", "BLA_ext", "CTX_sens",
)


def taban(ad: str) -> str:
    """The population name without its channel number."""
    parts = ad.split("_")
    while parts and parts[-1].isdigit():
        parts.pop()
    return "_".join(parts)
