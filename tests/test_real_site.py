"""Whole-site checks on the real content."""
import pytest

from portfolio.build import SitePaths, build_site
from tests.conftest import ROOT
from tests.sitecheck import check_site

GOOGLE_VERIFICATION = "google8a2b64d6ad204599.html"


@pytest.mark.parametrize("base", ["/", "/Portofolio/"])
def test_real_site_links(tmp_path, base):
    result = build_site(SitePaths.from_root(ROOT), tmp_path, base_url=base)
    assert check_site(tmp_path, base, ignore=result.passthrough) == []


def test_google_verification_file_is_at_the_root(built_real_site):
    text = (built_real_site / GOOGLE_VERIFICATION).read_text(encoding="utf-8")
    assert text.strip() == f"google-site-verification: {GOOGLE_VERIFICATION}"
    assert not (built_real_site / "assets" / GOOGLE_VERIFICATION).exists()


def test_no_private_data_in_output(built_real_site):
    text = "\n".join(p.read_text(encoding="utf-8") for p in built_real_site.rglob("*.html"))
    assert chr(0x2014) not in text
    assert chr(0x2013) not in text
