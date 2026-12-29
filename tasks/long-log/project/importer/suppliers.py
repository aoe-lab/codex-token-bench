"""Supplier settings, with a small cache in front of the settings table."""
import logging

log = logging.getLogger("importer.suppliers")

TABLE = {
    "ALPINE-CH": {"decimal": ".", "currency": "CHF"},
    "BRIGHT-UK": {"decimal": ".", "currency": "GBP"},
    "CORSO-IT": {"decimal": ",", "currency": "EUR"},
    "DELTA-NL": {"decimal": ",", "currency": "EUR"},
    "NORDIC-NO": {"decimal": ",", "currency": "NOK"},
    "ORCHID-SG": {"decimal": ".", "currency": "SGD"},
    "PACIFIC-CA": {"decimal": ".", "currency": "CAD"},
    "VERTEX-DE": {"decimal": ",", "currency": "EUR"},
    "VERTEX-US": {"decimal": ".", "currency": "USD"},
}

_cache = {}


def cache_key(supplier_id):
    return supplier_id.split("-")[0]


def settings_for(supplier_id):
    key = cache_key(supplier_id)
    if key not in _cache:
        log.debug("settings cache miss supplier=%s", supplier_id)
        _cache[key] = TABLE[supplier_id]
    return _cache[key]


def clear_cache():
    _cache.clear()
