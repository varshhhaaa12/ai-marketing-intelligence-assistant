
from app.seo.scoring import calculate_seo_score


def valid_audit():
    return {
        "title": "A Perfect SEO Friendly Website Title",
        "meta_description": "D" * 120,
        "h1_headings": ["Welcome"],
        "images": [{"src": "image.jpg", "has_alt": True}],
        "internal_links": [
            "page1", "page2", "page3", "page4", "page5"
        ]
    }


def test_perfect_seo_score():
    result = calculate_seo_score(valid_audit())
    assert result["seo_score"] == 100
    assert result["max_score"] == 100


def test_missing_title_reduces_score():
    audit = valid_audit()
    audit["title"] = None

    result = calculate_seo_score(audit)

    assert result["seo_score"] < 100
    assert any("title" in r.lower() for r in result["recommendations"])


def test_images_without_alt_text():
    audit = valid_audit()
    audit["images"] = [{"src": "image.jpg", "has_alt": False}]

    result = calculate_seo_score(audit)

    assert result["seo_score"] < 100
    assert any("alt text" in r.lower() for r in result["recommendations"])


def test_empty_website_data():
    audit = {
        "title": None,
        "meta_description": None,
        "h1_headings": [],
        "images": [],
        "internal_links": []
    }

    result = calculate_seo_score(audit)

    assert result["seo_score"] == 0
    assert result["max_score"] == 100
    assert len(result["recommendations"]) > 0


def test_title_and_description_lower_boundaries():
    audit = valid_audit()
    audit["title"] = "T" * 30
    audit["meta_description"] = "D" * 120

    result = calculate_seo_score(audit)

    assert result["seo_score"] == 100


def test_title_and_description_upper_boundaries():
    audit = valid_audit()
    audit["title"] = "T" * 60
    audit["meta_description"] = "D" * 160

    result = calculate_seo_score(audit)

    assert result["seo_score"] == 100


def test_multiple_h1_headings():
    audit = valid_audit()
    audit["h1_headings"] = ["Heading 1", "Heading 2"]

    result = calculate_seo_score(audit)

    assert result["seo_score"] < 100
    assert any("H1" in r for r in result["recommendations"])


def test_partial_image_alt_text():
    audit = valid_audit()
    audit["images"] = [
        {"src": "image1.jpg", "has_alt": True},
        {"src": "image2.jpg", "has_alt": False}
    ]

    result = calculate_seo_score(audit)

    assert result["seo_score"] == 90


def test_fewer_than_five_internal_links():
    audit = valid_audit()
    audit["internal_links"] = ["page1", "page2", "page3"]

    result = calculate_seo_score(audit)

    assert result["seo_score"] == 92
    assert any("internal links" in r.lower() for r in result["recommendations"])


def test_no_internal_links():
    audit = valid_audit()
    audit["internal_links"] = []

    result = calculate_seo_score(audit)

    assert result["seo_score"] == 80
