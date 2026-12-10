"""Static checks for sounaks.com. Run: pytest -q _tests
(Folders starting with "_" are not published by GitHub Pages.)"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CLIENT = "ca-pub-4004723948464629"
ADS_LINE = "google.com, pub-4004723948464629, DIRECT, f08c47fec0942fa0"
PAGES = sorted(p.name for p in ROOT.glob("*.html"))
# contact.html is only a legacy redirect; all public content pages use site.css.
CONTENT_PAGES = [p for p in PAGES if p != "contact.html"]
FOOTER_PAGES = CONTENT_PAGES


def read(name):
    return (ROOT / name).read_text(encoding="utf-8", errors="replace")


def test_privacy_page_exists():
    assert "privacy.html" in PAGES


@pytest.mark.parametrize("page", PAGES)
def test_adsense_loader_is_not_served_before_approval(page):
    html = read(page)
    assert "adsbygoogle.js" not in html
    assert "google-adsense-account" not in html


@pytest.mark.parametrize("page", CONTENT_PAGES)
def test_public_pages_use_responsive_viewport(page):
    assert 'name="viewport" content="width=device-width, initial-scale=1"' in read(page)


def test_viewport_plain_page_reflows():
    assert '<meta name="viewport" content="width=device-width, initial-scale=1">' in read("buddha.html")


@pytest.mark.parametrize("page", FOOTER_PAGES)
def test_footer_year_and_privacy_link(page):
    html = read(page)
    assert "&#169; 2026 Sounak Choudhury" in html
    assert 'href="privacy.html"' in html


@pytest.mark.parametrize("page", CONTENT_PAGES)
def test_shared_header_uses_original_graphic_logo(page):
    html = read(page)
    assert 'class="brand"' in html
    assert 'src="wpimages/wpf9bda742_06.png" alt="Sounak Software"' in html


@pytest.mark.parametrize("page", ["index.html", "indiangold.html", "planethour.html", "deskstop.html", "privacy.html"])
def test_footer_has_visible_policy_links(page):
    html = read(page)
    for link in ("about.html", "terms.html", "disclaimer.html"):
        assert f'href="{link}"' in html
    assert "#fff4ec" in html


def test_about_and_policy_pages_exist():
    for page in ("about.html", "terms.html", "disclaimer.html"):
        assert page in PAGES


def test_about_page_has_contact_email_and_identity():
    html = read("about.html")
    assert 'mailto:admin@sounaks.com' in html
    assert "Sounak Choudhury" in html


def test_legacy_contact_url_redirects_to_about():
    html = read("contact.html")
    assert 'url=about.html' in html
    assert 'rel="canonical"' not in html or "about.html" in html


@pytest.mark.parametrize("page", PAGES)
def test_no_stale_copyright(page):
    assert "2024 Sounak" not in read(page)


def test_ads_txt():
    assert read("ads.txt").strip() == ADS_LINE


def test_robots_allows_crawlers():
    lines = [l.strip() for l in read("robots.txt").splitlines()]
    assert "Disallow: /" not in lines
    assert "User-agent: *" in lines


def test_privacy_covers_current_services():
    html = read("privacy.html")
    for phrase in ("No advertising is currently displayed", "External services", "GitHub Privacy Statement"):
        assert phrase in html


# --- Download links point at GitHub releases (2026-10-14) ---
GH = "https://github.com/sounak3"
APPS = {
    "deskstop.html": ("desktime", "1.1", "DeskStop-1.1.msi", "DeskStop-1.1.dmg", "deskstop_1.1-release_amd64.deb"),
    "indiangold.html": ("indiangold", "5.0", "IndianGold-5.0.msi", "IndianGold-5.0.dmg", "indiangold_5.0-release_amd64.deb"),
    "planethour.html": ("planethour", "v2.1", "PlanetHour-2.1.msi", "PlanetHour-2.1.dmg", "planethour_2.1-release_amd64.deb"),
}
LICENSES = {
    "deskstop.html": f"{GH}/desktime/blob/main/LICENSE.md",
    "indiangold.html": f"{GH}/indiangold/blob/master/LICENSE.md",
    "planethour.html": f"{GH}/planethour/blob/main/LICENSE",
}


@pytest.mark.parametrize("page", APPS)
def test_download_button_opens_latest_release(page):
    repo = APPS[page][0]
    assert f'href="{GH}/{repo}/releases/latest"' in read(page)


@pytest.mark.parametrize("page", APPS)
def test_license_link_points_at_repo(page):
    assert f'href="{LICENSES[page]}"' in read(page)


def test_indiangold_no_old_zip_or_java_requirement():
    html = read("indiangold.html")
    for old in ("sw/IndianGold_v3.0.zip", "sw/IndianGoldv3_source_files.zip", "Java Runtime Environment 1.4"):
        assert old not in html


def test_indiangold_source_button_opens_repository():
    assert f'href="{GH}/indiangold"' in read("indiangold.html")


def test_planethour_keeps_phone_downloads():
    html = read("planethour.html")
    assert 'href="sw/planethour.jar"' in html
    assert 'href="sw/planethour_mini.jar"' in html
    assert "PlanetHour v2.1 is free software" in html


def test_os_icon_images_exist():
    for name in ("os-github.png", "os-windows.png", "os-linux.png", "os-macos.png"):
        assert (ROOT / "wpimages" / name).is_file()


@pytest.mark.parametrize("page", ("planethour.html", "indiangold.html", "deskstop.html"))
def test_platform_downloads_have_labels_and_git_zip(page):
    html = read(page)
    for label in ("Git zip", "Windows", "Ubuntu", "MacOS"):
        assert f"<span>{label}</span>" in html
    assert "/archive/refs/heads/" in html


# --- Content updates (2026-10-14) ---
def test_index_shows_latest_versions():
    html = read("index.html") + read("planethour.html") + read("indiangold.html") + read("deskstop.html")
    for current in ("PlanetHour", "DeskStop", "IndianGold"):
        assert current in html
    for old in ("PlanetHour v1.0", "PlanetHour v2.0", "DeskStop v1.0", "IndianGold v3.0"):
        assert old not in html


def test_index_has_product_menu():
    html = read("index.html")
    assert 'class="products-menu"' in html
    for product in ("planethour.html", "indiangold.html", "deskstop.html"):
        assert f'href="{product}"' in html
    assert "products.html" not in html
    assert "Must Reads" not in read("index.html")


def test_products_menu_floats_and_matches_navigation_states():
    css = read("site.css")
    assert ".site-header nav .products-menu { position:relative; display:block; flex:0 0 120px; width:120px; height:30px; }" in css
    assert ".products-dropdown { position:absolute;" in css
    assert "background-position:0 -60px; color:#fff" in css
    assert "background-position:0 -30px; color:#333" in css


def test_download_labels_are_vertical_and_theme_colored():
    css = read("site.css")
    assert "flex-direction:column" in css
    assert ".os-btn span { display:block; width:100%; color:inherit;" in css


def test_products_page_is_removed_from_published_site():
    assert not (ROOT / "products.html").exists()
    for page in PAGES:
        assert "products.html" not in read(page)


def test_contact_email():
    assert 'href="mailto:admin@sounaks.com"' in read("about.html")
    for page in PAGES:
        assert "hotmail" not in read(page), page


def test_indiangold_heading_without_version():
    html = read("indiangold.html")
    assert "<h1>IndianGold</h1>" in html
    assert "SoftwareApplication" in html


def test_indiangold_sidebar_without_java_and_7zip():
    html = read("indiangold.html")
    assert "java.com" not in html and "7-zip.org" not in html
    assert "System requirements" in html


def test_planethour_intro_mentions_desktop():
    assert "desktop computers and compatible feature phones" in read("planethour.html")


# --- Screenshot galleries open in a slideshow popup (2026-10-14) ---
GALLERY_COUNTS = {"indiangold.html": 3, "planethour.html": 7, "deskstop.html": 7}
THUMB_RE = re.compile(
    r'<a class="ss-thumb" href="(wpimages/[^"]+)" data-gallery="[a-z]+" data-caption="[^"]+">'
    r'<img src="(wpimages/[^"]+)"')


@pytest.mark.parametrize("page", GALLERY_COUNTS)
def test_gallery_uses_slideshow(page):
    html = read(page)
    thumbs = THUMB_RE.findall(html)
    assert len(thumbs) == GALLERY_COUNTS[page]
    for full, thumb in thumbs:
        assert (ROOT / full).is_file() and (ROOT / thumb).is_file(), (full, thumb)
    assert '<script src="wpscripts/slideshow.js"></script>' in html
    assert "wplightbox" not in html and 'rel="wplbox' not in html


def test_slideshow_script_handles_keys_and_autoplay():
    js = read("wpscripts/slideshow.js")
    for needle in ("ArrowLeft", "ArrowRight", "Escape", "setInterval", "ss-overlay", "touchstart"):
        assert needle in js, needle


def test_new_app_screenshots():
    ig, ph = read("indiangold.html"), read("planethour.html")
    for name in ("ig-main", "ig-settings-units", "ig-settings-rates"):
        assert f"wpimages/{name}.png" in ig
    for name in ("ph-expanded", "ph-compact", "ph-settings", "ph-about"):
        assert f"wpimages/{name}.png" in ph


def test_indiangold_new_features_current():
    html = read("indiangold.html")
    assert "traditional Indian weight units" in html
    assert "Provision to show / hide weight unit" not in html


OLD_SCRIPTS = ["jspngfix.js", "jsFlashVer.js", "jquery-3.7.1.js", "jquery.wplightbox.js", "blank.gif"]


@pytest.mark.parametrize("page", PAGES)
def test_no_obsolete_scripts(page):
    # IE5.5/6 PNG fix, Flash detection and jQuery (only the old lightbox used it) are gone.
    html = read(page)
    for name in OLD_SCRIPTS + ["OnLoadPngFix", "blankSrc"]:
        assert name not in html, name


def test_obsolete_script_files_removed():
    for name in OLD_SCRIPTS:
        assert not (ROOT / "wpscripts" / name).exists(), name


def test_favicon_files():
    import struct
    ico = (ROOT / "favicon.ico").read_bytes()
    reserved, kind, count = struct.unpack_from("<HHH", ico)
    assert (reserved, kind) == (0, 1)
    sizes = {ico[6 + 16 * i] for i in range(count)}
    assert {16, 32, 48} <= sizes
    png = (ROOT / "apple-touch-icon.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", png[16:24]) == (180, 180)


@pytest.mark.parametrize("page", PAGES)
def test_favicon_links(page):
    assert (ROOT / "favicon.ico").is_file() and (ROOT / "apple-touch-icon.png").is_file()


def test_no_unused_dependabot_config():
    # The site has no package manifests, so Dependabot has nothing to update.
    assert not (ROOT / ".github" / "dependabot.yaml").exists()


def test_planethour_page_has_no_old_desktop_version():
    html = read("planethour.html")
    assert "v2.0" not in html and "2.0.msi" not in html
    assert "Desktop v2.1" in html and "PlanetHour v2.1 is free software" in html


def test_product_pages_use_responsive_gallery_layout():
    for page in APPS:
        html = read(page)
        assert 'name="viewport" content="width=device-width, initial-scale=1"' in html
        assert '<section class="product-gallery"><h2>Screenshots</h2>' in html
        assert html.index("product-gallery") < html.index("product-copy")


# --- Visit statistics (Umami on numerapp.com, 2026-10-15) ---
UMAMI_TAG = ('<script defer src="https://numerapp.com/s.js" data-website-id="06fc6537-553a-4007-8a9f-8bb31f948812" '
             'data-host-url="https://numerapp.com" data-domains="sounaks.com" data-do-not-track="true"></script>')


@pytest.mark.parametrize("page", [p for p in PAGES if p != "contact.html"])
def test_umami_tag_on_every_page(page):
    html = read(page)
    assert html.count(UMAMI_TAG) == 1
    assert html.index(UMAMI_TAG) < html.index("</head>")


def test_privacy_visit_statistics():
    html = read("privacy.html")
    for phrase in ("Visit statistics", "Umami analytics hosted by NumerApp", "screen size, language and country", "Do Not Track", "Last updated: 2 December 2026"):
        assert phrase in html, phrase
    assert "No advertising is currently displayed" in html


def test_privacy_page_is_responsive():
    assert 'name="viewport" content="width=device-width, initial-scale=1"' in read("privacy.html")
