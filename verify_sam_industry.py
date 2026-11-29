"""Verify the saved aggregate SAM industry snapshot; no network or database access."""
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SNAPSHOT = ROOT / 'sam-industry-snapshots/20261129T221340Z'
SECTOR_SOURCE = 'https://www.census.gov/programs-surveys/economic-census/year/2022/guidance/understanding-naics.html'
SECTORS = {
    '11': ('Agriculture, Forestry, Fishing and Hunting', ['11']),
    '21': ('Mining, Quarrying, and Oil and Gas Extraction', ['21']),
    '22': ('Utilities', ['22']),
    '23': ('Construction', ['23']),
    '31-33': ('Manufacturing', ['31', '32', '33']),
    '42': ('Wholesale Trade', ['42']),
    '44-45': ('Retail Trade', ['44', '45']),
    '48-49': ('Transportation and Warehousing', ['48', '49']),
    '51': ('Information', ['51']),
    '52': ('Finance and Insurance', ['52']),
    '53': ('Real Estate and Rental and Leasing', ['53']),
    '54': ('Professional, Scientific, and Technical Services', ['54']),
    '55': ('Management of Companies and Enterprises', ['55']),
    '56': ('Administrative and Support and Waste Management and Remediation Services', ['56']),
    '61': ('Educational Services', ['61']),
    '62': ('Health Care and Social Assistance', ['62']),
    '71': ('Arts, Entertainment, and Recreation', ['71']),
    '72': ('Accommodation and Food Services', ['72']),
    '81': ('Other Services (except Public Administration)', ['81']),
    '92': ('Public Administration', ['92']),
}


def summary():
    raw_bytes = (SNAPSHOT / 'query-receipt.json').read_bytes()
    receipt = json.loads(raw_bytes)
    provenance = json.loads((SNAPSHOT / 'source-provenance.json').read_text(encoding='utf-8'))
    assert set(receipt) == {'observed_at', 'source', 'query', 'groups', 'columns', 'scope'}
    assert receipt['source'] == 'sam'
    assert receipt['columns'] == ['naics_prefix', 'record_count', 'unknown_deadline_count']
    assert 'GROUP BY substr(naics,1,2)' in receipt['query']
    assert "source='sam' AND status='active'" in receipt['query']
    assert "julianday(deadline)>julianday('now')" in receipt['query']
    observed = datetime.fromisoformat(receipt['observed_at'])
    imported = datetime.fromisoformat(provenance['last_successful_import_checkpoint_utc'])
    assert observed.utcoffset() == imported.utcoffset() == timedelta(0)
    assert imported <= observed and SNAPSHOT.name == observed.strftime('%Y%m%dT%H%M%SZ')
    assert set(provenance) == {'source', 'public_extract', 'last_successful_import_checkpoint_utc', 'health_read_after_count', 'fetch_error_present', 'source_available', 'terms', 'terms_reviewed_date'}
    assert provenance['source'] == 'https://sam.gov/data-services/Contract%20Opportunities/daily'
    assert provenance['public_extract'].endswith('ContractOpportunitiesFullCSV.csv?privacy=Public')
    assert provenance['fetch_error_present'] is False and provenance['source_available'] is True
    prefixes = {}
    allowed = {prefix for _, codes in SECTORS.values() for prefix in codes}
    for prefix, count, unknown in receipt['groups']:
        assert prefix in allowed and prefix not in prefixes
        assert type(count) is int and count > 0
        assert type(unknown) is int and 0 <= unknown <= count
        prefixes[prefix] = (count, unknown)
    sectors = []
    for code, (label, codes) in SECTORS.items():
        count = sum(prefixes.get(prefix, (0, 0))[0] for prefix in codes)
        if count:
            sectors.append({'sector': code, 'label': label, 'naics_prefixes': codes,
                            'record_count': count,
                            'unknown_deadline_count': sum(prefixes.get(prefix, (0, 0))[1] for prefix in codes),
                            'search_urls': ['https://getcontractalerts.com/us/naics-contract-alerts?naics=' + prefix for prefix in codes]})
    sectors.sort(key=lambda row: (-row['record_count'], row['sector']))
    assert sum(row['record_count'] for row in sectors) == sum(count for count, _ in prefixes.values()) == 3296
    assert sum(row['unknown_deadline_count'] for row in sectors) == 0
    counts = {row['sector']: row['record_count'] for row in sectors}
    assert counts['31-33'] == 1901 and counts['44-45'] == 3 and counts['48-49'] == 58
    assert len(prefixes) == 23 and len(sectors) == 19
    return {
        'schema_version': 'sam-industry-aggregate-1.0',
        'observed_at_utc': receipt['observed_at'],
        'source_provenance': provenance,
        'raw_receipt_sha256': hashlib.sha256(raw_bytes).hexdigest(),
        'count_unit': 'Imported active SAM notice records with a future or absent response deadline',
        'geography_filter': None,
        'minimum_response_days_filter': None,
        'sector_classification_source': SECTOR_SOURCE,
        'grouping': 'First two digits of the stored NAICS code; 31-33, 44-45 and 48-49 combined as NAICS sectors',
        'totals': {'record_count': 3296, 'unknown_deadline_count': 0, 'observed_prefixes': 23, 'sectors_with_records': 19},
        'sectors': sectors,
    }


def main():
    data = summary()
    path = SNAPSHOT / 'sector-summary.json'
    assert json.loads(path.read_text(encoding='utf-8')) == data, 'Saved sector summary differs from receipt-derived result'
    publication = (ROOT / 'SAM-INDUSTRY-SNAPSHOT-20261129.md').read_text(encoding='utf-8')
    for row in data['sectors']:
        assert f"| {row['sector']} | {row['label']} | {row['record_count']:,} |" in publication
    print('PASS SAM industry aggregate: raw field allowlist, UTC/checkpoint order, 23 prefixes, 19 combined sectors, 3,296 records, zero unknown deadlines, JSON rebuild and publication table agreement')


if __name__ == '__main__':
    main()
