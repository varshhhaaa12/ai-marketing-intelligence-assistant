
def calculate_seo_score(audit):
    score = 0
    recommendations = []

    # 1. Page Title (20 points)
    title = audit.get("title")

    if title and 30 <= len(title) <= 60:
        score += 20
    else:
        recommendations.append(
            "Add an SEO-friendly title between 30 and 60 characters."
        )

    # 2. Meta Description (20 points)
    description = audit.get("meta_description")

    if description and 120 <= len(description) <= 160:
        score += 20
    else:
        recommendations.append(
            "Add a meta description between 120 and 160 characters."
        )

    # 3. H1 Heading (20 points)
    headings = audit.get("h1_headings", [])

    if len(headings) == 1:
        score += 20
    else:
        recommendations.append(
            "Use exactly one H1 heading on the page."
        )

    # 4. Image Alt Text (20 points)
    images = audit.get("images", [])

    if images:
        images_with_alt = sum(
            1 for image in images if image.get("has_alt")
        )

        alt_percentage = images_with_alt / len(images)

        score += round(20 * alt_percentage)

        if alt_percentage < 1:
            recommendations.append(
                "Add descriptive alt text to all images."
            )
    else:
        recommendations.append("Add relevant images with alt text.")

    # 5. Internal Links (20 points)
    links = audit.get("internal_links", [])

    if len(links) >= 5:
        score += 20
    else:
        score += len(links) * 4
        recommendations.append(
            "Add more internal links to improve website navigation."
        )

    return {
        "seo_score": score,
        "max_score": 100,
        "recommendations": recommendations
    }
