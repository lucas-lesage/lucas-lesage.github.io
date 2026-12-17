"""Visit statistics with GoatCounter: counter script, footer notice, configuration."""
import re

import pytest

from portfolio.build import build_site
from portfolio.config import load_config
from portfolio.errors import ContentError
from tests.conftest import ROOT, fixture_paths, write_config

SCRIPT = 'data-goatcounter="https://lucaslesage.goatcounter.com/count"'
COUNT_JS = 'src="https://gc.zgo.at/count.js"'


def test_real_config_reads_goatcounter_code():
    assert load_config(ROOT / "content/site.yaml").goatcounter == "lucaslesage"


@pytest.mark.parametrize("page", [
    "fr/index.html", "en/projects/index.html", "fr/projets/lincoln-proteases/index.html",
    "en/background/index.html", "404.html",
])
def test_counter_on_every_page(built_real_site, page):
    html = (built_real_site / page).read_text(encoding="utf-8")
    assert SCRIPT in html and COUNT_JS in html
    assert html.count("gc.zgo.at") == 1


def test_no_counter_on_root_redirect(built_real_site):
    # The root page only redirects to /fr/ or /en/: counting it would count each visit twice.
    assert "gc.zgo.at" not in (built_real_site / "index.html").read_text(encoding="utf-8")


def test_footer_mentions_statistics(built_real_site):
    fr = (built_real_site / "fr/index.html").read_text(encoding="utf-8")
    en = (built_real_site / "en/index.html").read_text(encoding="utf-8")
    assert "Statistiques de visite anonymes, sans cookie (GoatCounter)." in fr
    assert "Anonymous visit statistics, no cookies (GoatCounter)." in en


def test_no_counter_and_no_notice_without_code(tmp_path):
    # The fixture site.yaml has no analytics section: statistics are off.
    build_site(fixture_paths(), tmp_path)
    text = "\n".join(p.read_text(encoding="utf-8") for p in tmp_path.rglob("*.html"))
    assert "gc.zgo.at" not in text and "goatcounter" not in text.lower()


@pytest.mark.parametrize("code", [
    "Lucas Lesage", "lucas.lesage", "-lucas", "https://lucaslesage.goatcounter.com",
])
def test_invalid_goatcounter_code_is_reported(tmp_path, code):
    with pytest.raises(ContentError, match="analytics.goatcounter"):
        load_config(write_config(tmp_path, analytics={"goatcounter": code}))


def test_root_redirect_keeps_the_query_string():
    # ?ref=cv or ?utm_campaign=... must survive the redirect so GoatCounter records the source.
    js = (ROOT / "static/js/lang.js").read_text(encoding="utf-8")
    assert re.search(r"location\.replace\([^;]*location\.search", js)
