"""Verify the dated public US federal resource pack with Python's standard library."""
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
FIELDS = ["title", "buyer", "official_notice_url", "response_deadline", "naics",
          "state", "set_aside", "notice_type"]
EXPECTED_COUNTS = {"561720": 11, "238220": 25, "561730": 8}
SOURCE = "https://sam.gov/data-services/Contract%20Opportunities/daily"
CONTEXT = "https://getcontractalerts.com/insights/federal-facilities-contracts-2026-11-28"


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


def verify():
    checksums = {}
    for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        assert name not in checksums and path.is_relative_to(ROOT), name
        assert re.fullmatch(r"[a-f0-9]{64}", digest), name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
        checksums[name] = digest

    paths = sorted((ROOT / "us-federal-snapshots").glob("*/snapshot.json"))
    assert paths, "No US federal snapshots found"
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert set(data) == {"observed_utc", "source_modified", "source", "counts", "rows",
                             "observed_display", "source_modified_display", "industries",
                             "canonical_context", "opportunities_csv_sha256"}
        observed = datetime.fromisoformat(data["observed_utc"])
        modified = datetime.fromisoformat(data["source_modified"])
        assert observed.utcoffset() == modified.utcoffset() == timedelta(0)
        assert modified <= observed and path.parent.name == observed.strftime("%Y%m%dT%H%M%SZ")
        assert data["source"] == SOURCE and data["canonical_context"] == CONTEXT
        assert data["counts"] == EXPECTED_COUNTS
        assert data["observed_display"] == observed.strftime("%B %d, %Y at %H:%M UTC")
        assert data["source_modified_display"] == modified.strftime("%B %d, %Y at %H:%M UTC")

        csv_path = path.parent / "opportunities.csv"
        header, rows = read_csv(csv_path)
        assert header == FIELDS and rows == data["rows"]
        assert len(rows) == len({row["official_notice_url"] for row in rows}) == 44
        assert dict(Counter(row["naics"] for row in rows)) == EXPECTED_COUNTS
        for row in rows:
            assert set(row) == set(FIELDS) and all(isinstance(v, str) for v in row.values())
            assert all(row[key] for key in ("title", "buyer", "official_notice_url", "response_deadline", "naics", "notice_type"))
            url = urlsplit(row["official_notice_url"])
            assert (url.scheme, url.netloc, url.query, url.fragment) == ("https", "sam.gov", "", "")
            assert re.fullmatch(r"/opp/[a-f0-9]{32}/view", url.path)
            deadline = datetime.fromisoformat(row["response_deadline"])
            assert deadline.utcoffset() is not None and deadline > observed + timedelta(days=3)
            assert row["notice_type"] in {"Solicitation", "Combined Synopsis/Solicitation"}
            assert row["state"] == "" or re.fullmatch(r"[A-Z]{2}", row["state"])
            assert not any("@" in value for value in row.values()), "Unexpected contact data"
        csv_hash = hashlib.sha256(csv_path.read_bytes()).hexdigest()
        assert data["opportunities_csv_sha256"] == csv_hash

        assert len(data["industries"]) == 3
        assert {i["code"]: i["count"] for i in data["industries"]} == EXPECTED_COUNTS
        for industry in data["industries"]:
            assert set(industry) == {"name", "short", "code", "count", "path"}
            assert industry["path"] in {"/us/janitorial-contracts", "/us/hvac-contracts", "/us/grounds-maintenance-contracts"}

        package = json.loads((path.parent / "datapackage.json").read_text(encoding="utf-8"))
        assert set(package) == {"profile", "name", "title", "description", "homepage", "created", "keywords", "sources", "contributors", "resources"}
        assert package["profile"] == "tabular-data-package"
        assert package["homepage"] == CONTEXT and package["created"] == data["observed_utc"]
        assert package["sources"] == [
            {"title": "SAM.gov daily public contract opportunities", "path": SOURCE},
            {"title": "SAM.gov terms of use", "path": "https://sam.gov/about/terms-of-use"}]
        assert package["contributors"] == [{"title": "Get Contract Alerts", "path": "https://getcontractalerts.com/", "role": "publisher"}]
        assert len(package["resources"]) == 1
        resource = package["resources"][0]
        assert set(resource) == {"name", "path", "format", "mediatype", "encoding", "hash", "schema"}
        assert resource["name"] == "opportunities" and resource["path"] == "opportunities.csv"
        assert (resource["format"], resource["mediatype"], resource["encoding"]) == ("csv", "text/csv", "utf-8")
        assert resource["hash"] == "sha256:" + csv_hash
        assert resource["schema"] == {"fields": [{"name": field, "type": "string"} for field in FIELDS], "primaryKey": "official_notice_url"}
        for filename in ("snapshot.json", "opportunities.csv", "datapackage.json"):
            assert (path.parent / filename).relative_to(ROOT).as_posix() in checksums

    for industry in ("janitorial", "hvac", "grounds"):
        name = f"worksheets/federal-{industry}-bid-review.csv"
        header, rows = read_csv(ROOT / name)
        assert name in checksums
        assert header == ["review_item", "what_to_record", "source_document_and_revision", "notes_or_next_action"]
        assert len(rows) == len({row["review_item"] for row in rows}) == 8
        for row in rows:
            assert row["review_item"] and row["what_to_record"]
            assert row["source_document_and_revision"] == row["notes_or_next_action"] == ""

    manifest_name = "worksheets/federal-bid-review-manifest-20261128.json"
    manifest = json.loads((ROOT / manifest_name).read_text(encoding="utf-8"))
    assert manifest_name in checksums
    assert set(manifest) == {"schema", "publisher", "edition", "paper", "source_csv_hash_method", "documents"}
    assert manifest["schema"] == "us-federal-printable-bid-review-1.0"
    assert manifest["publisher"] == "Get Contract Alerts" and manifest["edition"] == "2026-11-28"
    assert manifest["paper"] == "US Letter (8.5 x 11 inches)"
    assert manifest["source_csv_hash_method"] == "SHA-256 after normalizing CRLF line endings to LF"
    assert [doc["industry"] for doc in manifest["documents"]] == ["janitorial", "hvac", "grounds"]
    for doc in manifest["documents"]:
        assert set(doc) == {"industry", "pdf", "pdf_sha256", "page_count", "paper", "review_items",
                            "source_csv", "source_csv_lf_sha256", "guide_url"}
        industry = doc["industry"]
        assert doc["pdf"] == f"federal-{industry}-bid-review.pdf"
        assert doc["source_csv"] == f"worksheets/federal-{industry}-bid-review.csv"
        assert doc["page_count"] == 1 and doc["paper"] == "US Letter" and doc["review_items"] == 8
        guide_key = "grounds-maintenance" if industry == "grounds" else industry
        assert doc["guide_url"] == f"https://getcontractalerts.com/guides/federal-{guide_key}-bid-checklist"
        pdf_name = "worksheets/" + doc["pdf"]
        pdf_bytes = (ROOT / pdf_name).read_bytes()
        assert pdf_name in checksums
        assert pdf_bytes.startswith(b"%PDF-") and pdf_bytes.rstrip().endswith(b"%%EOF")
        assert len(re.findall(rb"/Type\s*/Page\b", pdf_bytes)) == 1, pdf_name
        assert re.search(rb"/MediaBox\s*\[\s*0\s+0\s+612\s+792\s*\]", pdf_bytes), pdf_name
        assert hashlib.sha256(pdf_bytes).hexdigest() == doc["pdf_sha256"] == checksums[pdf_name]
        csv_bytes = (ROOT / doc["source_csv"]).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(csv_bytes).hexdigest() == doc["source_csv_lf_sha256"]
    print("PASS US federal: 44 unique records (11 janitorial, 25 HVAC, 8 landscaping); "
          "exact public-field allowlists, official URLs, deadlines, CSV/JSON/schema/hash agreement; "
          "three blank eight-item CSV worksheets, one-page US-Letter PDFs, printable manifest and publication checksums")


if __name__ == "__main__":
    verify()
