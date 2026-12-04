
import logging
from pathlib import Path

from scripts.extract import extract_all
from scripts.transform import transform_all
from scripts.load import load_all
from scripts.validate import validate_all


# Configuration des logs
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "etl.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ],
    force=True
)

logger = logging.getLogger(__name__)


def run_pipeline():
    try:
        logger.info("========== DÉBUT DU PIPELINE ETL ==========")

        # 1. Extraction
        logger.info("ÉTAPE 1 : EXTRACTION")
        source_data = extract_all()

        # 2. Transformation
        logger.info("ÉTAPE 2 : TRANSFORMATION")
        transformed_data = transform_all(source_data)

        # 3. Chargement
        logger.info("ÉTAPE 3 : CHARGEMENT")
        load_all(transformed_data)

        # 4. Validation
        logger.info("ÉTAPE 4 : VALIDATION")
        validate_all(transformed_data)

        logger.info("========== PIPELINE TERMINÉ AVEC SUCCÈS ==========")

    except Exception:
        logger.exception("ÉCHEC DU PIPELINE ETL")
        raise


if __name__ == "__main__":
    run_pipeline()
