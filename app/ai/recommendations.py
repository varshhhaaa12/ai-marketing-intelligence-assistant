
from app.ai.gemini_client import generate_response


def generate_seo_recommendations(audit, seo_analysis):

    prompt = f"""
    You are an expert SEO analyst.

    Analyze the following website audit data.

    Website Audit:
    {audit}

    SEO Score:
    {seo_analysis}

    Generate:
    1. Important SEO problems.
    2. Suggestions to improve website ranking.
    3. Content optimization recommendations.
    4. Technical SEO improvements.

    Give clear, practical recommendations.
    Use simple language.
    """

    return generate_response(prompt)


def generate_competitor_insights(
    website_a,
    website_b,
    metrics_a,
    metrics_b,
    score_a,
    score_b
):

    prompt = f"""
    You are an expert SEO competitor analysis assistant.

    Compare the SEO performance of the following two websites.

    WEBSITE A:
    URL: {website_a}
    SEO Score: {score_a}/100
    Metrics: {metrics_a}

    WEBSITE B:
    URL: {website_b}
    SEO Score: {score_b}/100
    Metrics: {metrics_b}

    Generate a detailed competitor analysis using these sections:

    ## 1. Overall Comparison
    Compare the SEO performance of both websites.

    ## 2. Strengths of Website A
    Identify the SEO strengths of Website A.

    ## 3. Strengths of Website B
    Identify the SEO strengths of Website B.

    ## 4. SEO Weaknesses
    Identify the weaknesses of both websites.

    ## 5. Recommendations for Website A
    Give practical suggestions to improve Website A.

    ## 6. Recommendations for Website B
    Give practical suggestions to improve Website B.

    ## 7. Final Verdict
    Explain which website performs better and why.

    Use simple language and Markdown headings.
    Give specific recommendations based on the supplied metrics.
    Do not invent information that is not available.
    """

    return generate_response(prompt)
