import logging

from .amounts import parse_price
from .suppliers import settings_for

log = logging.getLogger("importer.batch")


def import_batch(batch_id, supplier_id, records, control_total=None):
    """Import [(record_id, sku, price_text)]. Returns {sku: cents}. Logs every record."""
    prices = {}
    total = 0
    log.info("batch start batch=%s supplier=%s records=%d", batch_id, supplier_id, len(records))
    for record_id, sku, text in records:
        cents = parse_price(text, settings_for(supplier_id)["decimal"])
        log.debug("record imported batch=%s record=%s sku=%s raw=%s cents=%d",
                  batch_id, record_id, sku, text, cents)
        prices[sku] = cents
        total += cents
    if control_total is not None and total != control_total:
        log.warning("control total differs batch=%s expected=%d got=%d", batch_id, control_total, total)
    log.info("batch done batch=%s total=%d", batch_id, total)
    return prices
