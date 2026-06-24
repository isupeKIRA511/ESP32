CATEGORY_HEALTHY = "Healthy"
CATEGORY_DISEASE = "Disease"
CATEGORY_WEED = "Weed"
CATEGORY_INSECT = "Insect"
CATEGORY_RODENT = "Rodent"
CATEGORY_DIRTY = "Dirty_or_NonDisease"
CATEGORY_UNKNOWN = "Unknown"

CATEGORIES = {
    CATEGORY_HEALTHY,
    CATEGORY_DISEASE,
    CATEGORY_WEED,
    CATEGORY_INSECT,
    CATEGORY_RODENT,
    CATEGORY_DIRTY,
    CATEGORY_UNKNOWN,
}

CLASS_MAP = {
    "alfalfa-healthy": CATEGORY_HEALTHY,
    "wheat-healthy": CATEGORY_HEALTHY,
    "datepalm-healthy": CATEGORY_HEALTHY,
    "healthy": CATEGORY_HEALTHY,
    "alfalfa-common_leaf_spot": CATEGORY_DISEASE,
    "alfalfa-downy_mildew": CATEGORY_DISEASE,
    "alfalfa-verticillium_wilt": CATEGORY_DISEASE,
    "alfalfa-mosaic_virus": CATEGORY_DISEASE,
    "disease": CATEGORY_DISEASE,
    "weed": CATEGORY_WEED,
    "harmful_plant": CATEGORY_WEED,
    "insect": CATEGORY_INSECT,
    "aphid": CATEGORY_INSECT,
    "whitefly": CATEGORY_INSECT,
    "caterpillar": CATEGORY_INSECT,
    "grasshopper": CATEGORY_INSECT,
    "rodent": CATEGORY_RODENT,
    "rat": CATEGORY_RODENT,
    "mouse": CATEGORY_RODENT,
    "dirty": CATEGORY_DIRTY,
    "dirt": CATEGORY_DIRTY,
}


def map_yolo_class(raw_class_name: str | None) -> str:
    if not raw_class_name:
        return CATEGORY_UNKNOWN
    return CLASS_MAP.get(raw_class_name.strip().lower(), CATEGORY_UNKNOWN)

