#!/usr/bin/env python3
"""Tests for the Sinceretoons static site.

Run from the repository root:

    python3 -m unittest discover -s tests -v

No dependencies, no build step, no network. Every check here encodes a rule the
project has actually broken before, or a rule that would fail silently in a
browser (a missing asset, a stale id, a duplicated form embed, a wrong brand
spelling). These are the gates the studio previously ran by hand.
"""

import json
import os
import re
import struct
import unittest
import xml.dom.minidom
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = ["index.html", "privacy.html", "404.html", "assets/kindness-sheet.html"]

# The locked brand spellings, as the studio's lexicon records them.
BRAND_REQUIRED = ["Sinceretoons", "The Sincere Family"]
BRAND_HANDLES = {"sinceretoons"}  # every @handle in prose must be one of these
# Contact addresses the site may publish. The privacy contact is an interim
# personal inbox, to be replaced by a dedicated domain address when one exists.
BRAND_EMAILS = {"joshortiz56@gmail.com"}
PRIVACY_CONTACT = "joshortiz56@gmail.com"
# Site-wide rule (owner decision): no Sofrito domain address on any served page.
FORBIDDEN_CONTACT_DOMAIN = "sofritostudio"

# Spellings that must never appear again (the capture form's own title shipped
# with the channel name one letter short, and nothing caught it).
BRAND_FORBIDDEN = [
    r"\bSinceretoon\b",          # missing the trailing s
    r"Sincere\s+Toons",          # split into two words
    r"Sincere[\s-]+[Tt]oons",    # hyphenated or split
    r"SincereToons",              # camel case
    r"sincere\s+toons",          # lowercase, split
]

# Payload ceilings. The portraits were 1.09 MB of 560x560 PNG to fill 88-158px
# circles; this keeps them from creeping back.
MAX_PAGE_ASSET_BYTES = 120 * 1024
MAX_SINGLE_IMAGE_BYTES = 30 * 1024
MAX_OG_IMAGE_BYTES = 300 * 1024


class Site(HTMLParser):
    """Collects what the checks need from one HTML file."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []          # (name, dict(attrs))
        self.ids = []
        self.text_chunks = []
        self.inline_script = []  # script elements with no src
        self._skip_depth = 0     # depth inside style/script

    def handle_starttag(self, name, attrs):
        adict = dict(attrs)
        self.tags.append((name, adict))
        if adict.get("id"):
            self.ids.append(adict["id"])
        if name in ("style", "script"):
            self._skip_depth += 1
            if name == "script" and not adict.get("src"):
                self.inline_script.append(adict)

    def handle_endtag(self, name):
        if name in ("style", "script") and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data):
        if self._skip_depth == 0:
            self.text_chunks.append(data)

    # -- convenience views -------------------------------------------------
    def by_tag(self, name):
        return [a for (t, a) in self.tags if t == name]

    def first(self, name):
        found = self.by_tag(name)
        return found[0] if found else None

    @property
    def text(self):
        return " ".join(self.text_chunks)


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as handle:
        return handle.read()


def parse(path):
    parser = Site()
    parser.feed(read(path))
    return parser


def png_size(path):
    with open(os.path.join(ROOT, path), "rb") as handle:
        head = handle.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def is_local(ref):
    return not re.match(r"^(?:[a-z]+:|//|#|mailto:)", (ref or "").strip(), re.I)


class TestAssetsAndLinks(unittest.TestCase):
    """A missing file is a blank space on a live page and nobody gets an error."""

    def test_local_references_exist(self):
        missing = []
        for page in PAGES:
            base = os.path.dirname(page)
            doc = parse(page)
            refs = []
            for _name, attrs in doc.tags:
                for attr in ("href", "src"):
                    if attrs.get(attr):
                        refs.append(attrs[attr])
            for ref in refs:
                if not is_local(ref):
                    continue
                target = ref.split("#")[0].split("?")[0]
                if not target:
                    continue
                if target.startswith("/"):
                    full = target.lstrip("/")
                else:
                    full = os.path.normpath(os.path.join(base, target))
                if not os.path.exists(os.path.join(ROOT, full)):
                    missing.append("%s -> %s" % (page, ref))
        self.assertEqual([], missing, "referenced files that do not exist")

    def test_srcset_files_exist(self):
        missing = []
        for page in PAGES:
            base = os.path.dirname(page)
            for attrs in parse(page).by_tag("img"):
                for candidate in (attrs.get("srcset") or "").split(","):
                    url = candidate.strip().split(" ")[0]
                    if url.startswith("/"):
                        url = url.lstrip("/")
                    else:
                        url = os.path.normpath(os.path.join(base, url))
                    if not os.path.exists(os.path.join(ROOT, url)):
                        missing.append("%s -> %s" % (page, candidate.strip()))
        self.assertEqual([], missing)

    def test_no_root_absolute_local_paths(self):
        # Root-absolute paths break any deploy that is not served from /.
        # 404.html is the documented exception: it is served at arbitrary depths,
        # so its single link home must be absolute.
        offenders = []
        for page in PAGES:
            for _name, attrs in parse(page).tags:
                for attr in ("href", "src"):
                    value = attrs.get(attr) or ""
                    if not (value.startswith("/") and is_local(value)):
                        continue
                    if page == "404.html" and value == "/":
                        continue
                    offenders.append("%s %s=%s" % (page, attr, value))
        self.assertEqual([], offenders, "use relative paths for local files")

    def test_internal_page_links_resolve(self):
        linked = set()
        for page in PAGES:
            base = os.path.dirname(page)
            for attrs in parse(page).by_tag("a"):
                href = (attrs.get("href") or "").split("#")[0]
                if href and is_local(href):
                    target = href.lstrip("/") if href.startswith("/") else os.path.normpath(os.path.join(base, href))
                    if target.endswith(".html"):
                        linked.add(target)
        self.assertIn("index.html", linked, "some page should link home")
        self.assertIn("privacy.html", linked, "the privacy note must be reachable")

    def test_privacy_note_linked_from_landing_page(self):
        self.assertIn("privacy.html", read("index.html"))

    def test_external_links_are_https_and_safe(self):
        offenders = []
        for page in PAGES:
            for attrs in parse(page).by_tag("a"):
                href = attrs.get("href") or ""
                if href.startswith("http://"):
                    offenders.append("%s -> %s (insecure)" % (page, href))
                if attrs.get("target") == "_blank":
                    rel = (attrs.get("rel") or "").split()
                    if "noopener" not in rel:
                        offenders.append("%s -> %s (no noopener)" % (page, href))
        self.assertEqual([], offenders)


class TestDocumentStructure(unittest.TestCase):
    def test_every_page_declares_viewport(self):
        # The printable shipped without one: it opened from an email link on a
        # phone and rendered at desktop width, unreadable.
        for page in PAGES:
            viewport = parse(page).first("meta")
            values = [
                a.get("content", "")
                for (t, a) in parse(page).tags
                if t == "meta" and a.get("name") == "viewport"
            ]
            self.assertTrue(values, "%s is missing the viewport meta" % page)
            self.assertIn("width=device-width", values[0], page)

    def test_no_duplicate_ids(self):
        for page in PAGES:
            ids = parse(page).ids
            dupes = sorted({i for i in ids if ids.count(i) > 1})
            self.assertEqual([], dupes, "%s has duplicate ids" % page)

    def test_ids_used_by_javascript_exist(self):
        script = "".join(read(p) for p in ["assets/site.js", "assets/sheet.js"])
        wanted = set(re.findall(r"byId\('([^']+)'\)", script))
        wanted |= set(re.findall(r"getElementById\('([^']+)'\)", script))
        for page in ["index.html", "assets/kindness-sheet.html"]:
            present = set(parse(page).ids)
            usable = {i for i in wanted if i in present or i in {"printBtn"}}
            self.assertTrue(usable or not wanted, page)
        # Every id referenced from the landing page's script must exist there.
        landing = set(parse("index.html").ids)
        missing = {i for i in wanted if i not in landing and i != "printBtn"}
        self.assertEqual(set(), missing, "site.js references ids that do not exist")

    def test_single_form_embed(self):
        # Two copies of the iframe doubled the payload and could double-deliver
        # the sheet to one person.
        embeds = [
            a for a in parse("index.html").by_tag("iframe")
            if "docs.google.com" in (a.get("src") or "")
        ]
        self.assertEqual(1, len(embeds), "the Google Form must be embedded exactly once")

    def test_form_has_fallback_paths(self):
        html = read("index.html")
        self.assertIn("<noscript>", html, "a no-JS visitor needs a way to reach the form")
        self.assertGreaterEqual(
            len(re.findall(r'href="https://docs\.google\.com/forms/d/e/[^"]+/viewform"', html)),
            1,
            "the form URL needs a plain link, not only the iframe",
        )
        self.assertIn("mailto:joshortiz56@gmail.com", html)

    def test_images_have_alt_and_dimensions(self):
        for page in PAGES:
            for attrs in parse(page).by_tag("img"):
                self.assertTrue(attrs.get("alt"), "%s: img without alt" % page)
                self.assertTrue(attrs.get("width") and attrs.get("height"),
                                "%s: img without width/height" % page)

    def test_landmarks_and_skip_link(self):
        landing = parse("index.html")
        self.assertTrue(landing.by_tag("main"), "index.html needs a <main> landmark")
        self.assertTrue(
            [a for a in landing.by_tag("a") if (a.get("href") or "") == "#signup"],
            "index.html needs a skip link to the signup section",
        )

    def test_shared_head_metadata(self):
        landing = parse("index.html")
        props = {a.get("property") or a.get("name"): a.get("content") for (t, a) in landing.tags if t == "meta"}
        for key in ["og:title", "og:description", "og:image", "og:url", "twitter:card", "description"]:
            self.assertTrue(props.get(key), "index.html is missing %s" % key)
        canonical = [a for a in landing.by_tag("link") if a.get("rel") == "canonical"]
        self.assertTrue(canonical, "index.html is missing a canonical link")

    def test_open_graph_image(self):
        self.assertEqual((1200, 630), png_size("og-image.png"))
        self.assertLess(os.path.getsize(os.path.join(ROOT, "og-image.png")), MAX_OG_IMAGE_BYTES)

    def test_manifest_is_valid_and_icons_exist(self):
        manifest = json.loads(read("site.webmanifest"))
        self.assertTrue(manifest["name"] and manifest["icons"])
        sizes = {icon["sizes"] for icon in manifest["icons"]}
        self.assertIn("192x192", sizes)
        self.assertIn("512x512", sizes)
        for icon in manifest["icons"]:
            self.assertTrue(os.path.exists(os.path.join(ROOT, icon["src"].lstrip("/"))), icon["src"])

    def test_sitemap_and_robots(self):
        xml.dom.minidom.parseString(read("sitemap.xml"))
        robots = read("robots.txt")
        self.assertIn("Sitemap:", robots)
        for loc in re.findall(r"<loc>([^<]+)</loc>", read("sitemap.xml")):
            path = loc.replace("https://sinceretoons.pages.dev/", "") or "index.html"
            self.assertTrue(os.path.exists(os.path.join(ROOT, path)), "sitemap lists a missing page: " + loc)


def parse_headers_file():
    """Return an ordered list of (path, {header: value}) blocks from _headers."""
    blocks = []
    for raw in read("_headers").splitlines():
        line = raw.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if not line.startswith((" ", "\t")):
            blocks.append((line.strip(), {}))
        else:
            name, _sep, value = line.strip().partition(":")
            blocks[-1][1].setdefault(name.strip(), []).append(value.strip())
    return blocks


class TestHeadersAndCrawl(unittest.TestCase):
    def test_no_header_is_set_twice_on_one_path(self):
        for path, headers in parse_headers_file():
            for name, values in headers.items():
                self.assertEqual(1, len(values), "%s sets %s %d times" % (path, name, len(values)))

    def test_site_wide_headers_are_not_repeated_on_specific_paths(self):
        # Cloudflare combines values from every matching rule, so a header set on
        # /* and again on a narrower path produces a conflicting pair.
        blocks = dict(parse_headers_file())
        site_wide = blocks["/*"]
        for path, headers in blocks.items():
            if path == "/*":
                continue
            clash = set(headers) & set(site_wide)
            self.assertEqual(set(), clash, "%s repeats site-wide headers %s" % (path, sorted(clash)))

    def test_hsts_is_not_preloaded_or_applied_to_subdomains(self):
        hsts = dict(parse_headers_file())["/*"].get("Strict-Transport-Security", [""])[0]
        self.assertIn("max-age=", hsts)
        self.assertNotIn("preload", hsts)
        self.assertNotIn("includeSubDomains", hsts)

    def test_noindexed_page_is_not_blocked_in_robots(self):
        # A crawler blocked by robots.txt never sees X-Robots-Tag, so the two must agree.
        noindexed = [p for p, h in parse_headers_file() if "noindex" in h.get("X-Robots-Tag", [""])[0]]
        self.assertTrue(noindexed, "expected at least one noindex path (the printable)")
        robots = read("robots.txt")
        for path in noindexed:
            self.assertNotIn("Disallow: " + path, robots, "robots.txt blocks %s, hiding its noindex" % path)

    def test_manifest_uses_relative_paths(self):
        manifest = json.loads(read("site.webmanifest"))
        self.assertFalse(manifest["start_url"].startswith("/"))
        for icon in manifest["icons"]:
            self.assertFalse(icon["src"].startswith("/"), icon["src"])


class TestContentSecurity(unittest.TestCase):
    """The page must run under the CSP declared in _headers."""

    def test_no_inline_scripts(self):
        for page in PAGES:
            self.assertEqual([], parse(page).inline_script,
                             "%s has an inline <script>; CSP forbids it" % page)

    def test_no_inline_event_handlers(self):
        pattern = re.compile(r"\son[a-z]+\s*=", re.I)
        for page in PAGES:
            self.assertIsNone(pattern.search(read(page)), "%s uses an inline event handler" % page)

    def test_csp_allows_the_form_and_analytics(self):
        headers = read("_headers")
        self.assertIn("Content-Security-Policy", headers)
        self.assertIn("frame-src https://docs.google.com", headers)
        self.assertIn("umami-jet-alpha.vercel.app", headers)
        self.assertIn("nosniff", headers)
        self.assertIn("Referrer-Policy", headers)


class TestCspHardening(unittest.TestCase):
    def _csp(self):
        return dict(parse_headers_file())["/*"]["Content-Security-Policy"][0]

    def test_no_unsafe_inline_anywhere_in_the_policy(self):
        self.assertNotIn("unsafe-inline", self._csp())
        self.assertNotIn("unsafe-eval", self._csp())

    def test_printable_style_block_is_pinned_by_hash(self):
        import base64, hashlib
        content = re.search(r"<style>(.*?)</style>", read("assets/kindness-sheet.html"), re.S).group(1)
        digest = base64.b64encode(hashlib.sha256(content.encode("utf-8")).digest()).decode()
        self.assertIn("'sha256-%s'" % digest, self._csp(),
                      "the printable's <style> changed: update the style-src hash in _headers")

    def test_no_inline_style_attributes(self):
        for page in PAGES:
            self.assertIsNone(re.search(r'\sstyle="', read(page)), "%s uses a style attribute" % page)


class TestHygiene(unittest.TestCase):
    def test_no_email_address_inside_any_url(self):
        offenders = []
        for page in PAGES:
            for url in re.findall(r'https?://[^\s"\')]+', read(page)):
                if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", url, re.I):
                    offenders.append("%s: %s" % (page, url))
        self.assertEqual([], offenders, "email addresses must not appear in public URLs")

    def test_no_email_carrying_query_parameters(self):
        for page in PAGES:
            self.assertIsNone(re.search(r"[?&](email|e-?mail|address)=", read(page), re.I), page)

    def test_no_javascript_urls(self):
        for page in PAGES:
            self.assertNotIn("javascript:", read(page).lower(), page)

    def test_no_invisible_or_control_characters(self):
        import unicodedata
        bad = re.compile("[\u200b-\u200d\u2060\ufeff\u00ad\ufffd\u202a-\u202e\u2066-\u2069]")
        offenders = []
        for path in PAGES + ["assets/site.css", "assets/site.js", "assets/sheet.js", "assets/doc.css",
                             "_headers", "robots.txt", "sitemap.xml", "site.webmanifest"]:
            text = read(path)
            if bad.search(text):
                offenders.append(path + " (invisible character)")
            if any(unicodedata.category(c) == "Cc" and c not in "\n\r\t" for c in text):
                offenders.append(path + " (control character)")
        self.assertEqual([], offenders)


class TestBrandGate(unittest.TestCase):
    """The brand spell gate, automated. It has failed by hand before."""

    def _visible_text(self, page):
        return parse(page).text

    def test_forbidden_spellings(self):
        offenders = []
        for page in PAGES:
            text = self._visible_text(page)
            for pattern in BRAND_FORBIDDEN:
                for match in re.finditer(pattern, text):
                    offenders.append("%s: %r" % (page, match.group(0)))
        self.assertEqual([], offenders)

    def test_required_spellings_present(self):
        text = self._visible_text("index.html")
        for phrase in BRAND_REQUIRED:
            self.assertIn(phrase, text, "brand spelling missing: " + phrase)

    def test_social_handles_are_locked(self):
        offenders = []
        for page in PAGES:
            text = self._visible_text(page)
            for handle in re.findall(r"(?<![\w.])@([A-Za-z0-9._]+)", text):
                if handle.lower() not in BRAND_HANDLES:
                    offenders.append("%s: @%s" % (page, handle))
        self.assertEqual([], offenders)

    def test_contact_address_is_the_studio_one(self):
        text = " ".join(self._visible_text(p) for p in PAGES)
        for email in re.findall(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", text, re.I):
            if email.endswith(".png") or email.endswith(".html"):
                continue
            self.assertIn(email.lower(), BRAND_EMAILS, "unexpected contact address: " + email)

    def test_privacy_note_uses_the_privacy_contact(self):
        html = read("privacy.html")
        mailtos = re.findall(r'mailto:([^"?]+)', html)
        self.assertTrue(mailtos, "privacy.html needs a contact link")
        self.assertEqual({PRIVACY_CONTACT}, set(mailtos),
                         "privacy.html must use only the designated privacy contact")
        self.assertNotIn(FORBIDDEN_CONTACT_DOMAIN, html, "no Sofrito address on the privacy note")

    def test_no_sofrito_address_on_any_served_page(self):
        offenders = [p for p in PAGES if FORBIDDEN_CONTACT_DOMAIN in read(p).lower()]
        self.assertEqual([], offenders, "Sofrito address found on a served page")

    def test_family_members_are_named_consistently(self):
        text = self._visible_text("index.html")
        for name in ["Marcus", "Elena", "Eli", "Luna"]:
            self.assertIn(name, text)


def webp_size(path):
    """Read width and height from a WebP file's RIFF header (no dependencies)."""
    with open(os.path.join(ROOT, path), "rb") as handle:
        data = handle.read(30)
    assert data[:4] == b"RIFF" and data[8:12] == b"WEBP", path + " is not WebP"
    chunk = data[12:16]
    if chunk == b"VP8X":
        w = int.from_bytes(data[24:27], "little") + 1
        h = int.from_bytes(data[27:30], "little") + 1
        return w, h
    if chunk == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if chunk == b"VP8 ":
        return (int.from_bytes(data[26:28], "little") & 0x3FFF,
                int.from_bytes(data[28:30], "little") & 0x3FFF)
    raise AssertionError(path + ": unknown WebP chunk " + chunk.decode("latin1"))


class TestImageContract(unittest.TestCase):
    def test_no_unused_jpeg_fallbacks_ship(self):
        jpgs = [n for n in os.listdir(os.path.join(ROOT, "assets")) if n.endswith((".jpg", ".jpeg"))]
        self.assertEqual([], jpgs, "JPEG files nothing fetches: srcset supersedes src")

    def test_img_src_is_never_a_jpeg(self):
        for page in PAGES:
            for attrs in parse(page).by_tag("img"):
                self.assertFalse((attrs.get("src") or "").lower().endswith((".jpg", ".jpeg")), page)

    def test_srcset_widths_match_the_real_files(self):
        for page in PAGES:
            for attrs in parse(page).by_tag("img"):
                for candidate in (attrs.get("srcset") or "").split(","):
                    url, descriptor = candidate.strip().split(" ")
                    declared = int(descriptor.rstrip("w"))
                    w, h = webp_size(os.path.normpath(os.path.join(os.path.dirname(page), url)))
                    self.assertEqual((declared, declared), (w, h), "%s: %s" % (page, url))

    def test_build_script_rebuilds_every_served_portrait(self):
        script = read("scripts/build-images.sh")
        self.assertIn("assets/masters/", script)
        for name in ["marcus", "elena", "eli", "luna"]:
            self.assertIn(name, script)
            for width in ("176", "320"):
                self.assertTrue(os.path.exists(os.path.join(ROOT, "assets", "portrait-%s-%s.webp" % (name, width))))


class TestPerformanceBudget(unittest.TestCase):
    def test_ported_images_are_small(self):
        for name in sorted(os.listdir(os.path.join(ROOT, "assets"))):
            if not name.endswith((".webp", ".jpg", ".png")):
                continue
            size = os.path.getsize(os.path.join(ROOT, "assets", name))
            self.assertLess(size, MAX_SINGLE_IMAGE_BYTES, "%s is %d bytes" % (name, size))

    def test_landing_page_image_payload(self):
        total = 0
        for attrs in parse("index.html").by_tag("img"):
            for ref in [attrs.get("src")] + [
                c.strip().split(" ")[0] for c in (attrs.get("srcset") or "").split(",")
            ]:
                if ref and is_local(ref) and os.path.exists(os.path.join(ROOT, ref)):
                    total += os.path.getsize(os.path.join(ROOT, ref))
        self.assertLess(total, MAX_PAGE_ASSET_BYTES, "%d bytes of images" % total)

    def test_masters_are_not_served(self):
        for page in PAGES:
            self.assertNotIn("masters/", read(page), "%s references a master asset" % page)


def _lum(hexc):
    channels = [int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(fg, bg):
    hi, lo = sorted([_lum(fg), _lum(bg)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def css_colour(path, selector):
    """Return the colour declared on the first rule whose selector is exactly `selector`."""
    text = read(path)
    match = re.search(r"(?<![\w.#-])" + re.escape(selector) + r"\s*\{([^}]*)\}", text)
    assert match, "%s: no rule for %s" % (path, selector)
    colour = re.search(r"(?<![-\w])color:\s*#([0-9a-fA-F]{6})", match.group(1))
    assert colour, "%s: %s declares no colour" % (path, selector)
    return colour.group(1)


SITE_BG = "141a33"   # body's mid gradient stop, the ground all landing-page text sits on
WHITE = "ffffff"     # the printable's ground


class TestAccessibility(unittest.TestCase):
    """WCAG 2.1 AA: body text at least 4.5:1. Colours are read from the stylesheets themselves."""

    def test_landing_page_text_meets_aa(self):
        checks = [
            ("assets/site.css", ".formfallback", SITE_BG),
            ("assets/site.css", ".formfallback a", SITE_BG),
            ("assets/site.css", "footer", SITE_BG),
            ("assets/doc.css", "footer", SITE_BG),
        ]
        failures = []
        for path, selector, bg in checks:
            ratio = contrast(css_colour(path, selector), bg)
            if ratio < 4.5:
                failures.append("%s %s: %.2f:1" % (path, selector, ratio))
        self.assertEqual([], failures)

    def test_printable_text_meets_aa(self):
        sheet = "assets/kindness-sheet.html"
        checks = [".draw p", "header .brand", "footer", "header p", ".mission span"]
        failures = []
        for selector in checks:
            ratio = contrast(css_colour(sheet, selector), WHITE)
            if ratio < 4.5:
                failures.append("%s: %.2f:1" % (selector, ratio))
        self.assertEqual([], failures)

    def test_finder_status_is_a_live_region_that_is_always_rendered(self):
        doc = parse("index.html")
        status = [a for (t, a) in doc.tags if a.get("id") == "fstatus"]
        self.assertTrue(status, "index.html needs a persistent #fstatus live region")
        self.assertEqual("status", status[0].get("role"))
        self.assertIn("sr-only", status[0].get("class", ""), "the live region is visually hidden, not display:none")
        self.assertIn("fstatus", read("assets/site.js"), "site.js must write to the live region")

    def test_no_live_region_is_hidden_by_default(self):
        # A role=status element that starts display:none is not reliably announced.
        for (t, a) in parse("index.html").tags:
            if a.get("role") == "status":
                cls = a.get("class", "").split()
                self.assertNotIn("fhint", cls, "live regions must not be display:none by default")
                self.assertNotIn("fresults", cls, "live regions must not be display:none by default")

    def test_skip_link_target_is_focusable(self):
        doc = parse("index.html")
        targets = [a for (t, a) in doc.tags if a.get("id") == "signup"]
        self.assertTrue(targets)
        self.assertEqual("-1", targets[0].get("tabindex"), "the skip-link target must accept focus")


class TestDocumentation(unittest.TestCase):
    """The README calls its file list "the exact tree inventory". Hold it to that."""

    SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv"}
    SKIP_FILES = {".DS_Store", "Thumbs.db"}

    def _files(self):
        found = []
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in dirnames if d not in self.SKIP_DIRS]
            for name in filenames:
                if name in self.SKIP_FILES or name.endswith(".pyc"):
                    continue
                rel = os.path.relpath(os.path.join(dirpath, name), ROOT)
                found.append(rel.replace(os.sep, "/"))
        return sorted(found)

    def test_every_file_is_documented(self):
        readme = read("README.md")
        undocumented = [
            path for path in self._files()
            if path not in readme and os.path.basename(path) not in readme
        ]
        self.assertEqual([], undocumented, "files missing from the README inventory")

    def test_versions_agree_everywhere(self):
        build = re.search(r'<meta name="build" content="v([0-9.]+)">', read("index.html")).group(1)
        readme = re.search(r"Current source version: \*\*v([0-9.]+)\*\*", read("README.md")).group(1)
        top = re.search(r"^## v([0-9.]+) ", read("CHANGELOG.md"), re.M).group(1)
        self.assertEqual(build, readme, "README version differs from index.html build stamp")
        self.assertEqual(build, top, "newest CHANGELOG entry differs from index.html build stamp")

    def test_changelog_mentions_current_build(self):
        index = read("index.html")
        build = re.search(r'<meta name="build" content="([^"]+)">', index)
        self.assertIsNotNone(build, "index.html needs a build stamp to identify a deploy")
        self.assertIn(build.group(1), read("CHANGELOG.md"), "the current version is not in the changelog")


class TestDeployBundle(unittest.TestCase):
    """The deployable folder is staged by script; masters and source must never reach it."""

    def setUp(self):
        import subprocess, shutil
        self.stage = os.path.join(ROOT, "dist-site")
        self.script = os.path.join(ROOT, "scripts", "stage-deploy.sh")
        self.assertTrue(os.path.exists(self.script), "scripts/stage-deploy.sh is missing")
        subprocess.run(["bash", self.script], cwd=ROOT, check=True, capture_output=True)

    def test_masters_and_source_are_excluded(self):
        for forbidden in ["assets/masters", "tests", ".git", ".github", "scripts", "package.json"]:
            self.assertFalse(os.path.exists(os.path.join(self.stage, forbidden)),
                             "%s leaked into the deploy bundle" % forbidden)

    def test_served_pages_are_in_the_bundle(self):
        for page in PAGES + ["_headers", "robots.txt", "sitemap.xml", "site.webmanifest", "og-image.png"]:
            self.assertTrue(os.path.exists(os.path.join(self.stage, page)), page)

    def test_no_sofrito_address_in_the_bundle(self):
        hits = []
        for dirpath, _dirs, files in os.walk(self.stage):
            for name in files:
                if name.endswith((".html", ".js", ".css", ".xml", ".txt", ".webmanifest")):
                    with open(os.path.join(dirpath, name), encoding="utf-8") as fh:
                        if FORBIDDEN_CONTACT_DOMAIN in fh.read().lower():
                            hits.append(name)
        self.assertEqual([], hits)

    def test_dist_is_ignored_by_git(self):
        with open(os.path.join(ROOT, ".gitignore"), encoding="utf-8") as fh:
            self.assertIn("dist-site/", fh.read())


class TestPrintable(unittest.TestCase):
    def test_printable_is_self_contained(self):
        sheet = parse("assets/kindness-sheet.html")
        # Inline styles are allowed on this one page only (see _headers); it is
        # delivered by email link and may be saved or printed offline.
        self.assertTrue([t for (t, _a) in sheet.tags if t == "style"], "the printable carries its own CSS")
        self.assertTrue([a for a in sheet.by_tag("script") if a.get("src") == "sheet.js"])

    def test_printable_has_a_print_affordance(self):
        html = read("assets/kindness-sheet.html")
        self.assertIn("printBtn", html)
        self.assertIn("@media print", html)

    def test_printable_links_home(self):
        hrefs = [a.get("href") or "" for a in parse("assets/kindness-sheet.html").by_tag("a")]
        self.assertTrue(any("sinceretoons.pages.dev" in h for h in hrefs), "printable should link back")
        self.assertFalse(any(h.startswith("/") for h in hrefs), "printable must work when saved anywhere")


if __name__ == "__main__":
    unittest.main(verbosity=2)
