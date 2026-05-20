import logging
import os

def setup_logger(app_name='educational_app'):
    logger = logging.getLogger(app_name)
    logger.setLevel(logging.DEBUG)

    # File handler
    fh = logging.FileHandler('app.log')
    fh.setLevel(logging.INFO)
    
    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.DEBUG)

    formatter = logging.Formatter('[%(asctime)s] %(levelname)s in %(module)s: %(message)s')
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)

    if not logger.handlers:
        logger.addHandler(fh)
        logger.addHandler(ch)
    return logger 