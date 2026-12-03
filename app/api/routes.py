
from app.ai.recommendations import (
    generate_seo_recommendations,
    generate_competitor_insights
)

from app.crawler.website_crawler import fetch_page
from app.seo.scoring import calculate_seo_score
from app.reports.pdf_report import create_audit_pdf

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, field_validator
from urllib.parse import urlsplit


router = APIRouter(prefix="/api", tags=["SEO Audit"])


def validate_website_url(value):
    """Validate HTTP and HTTPS website URLs."""

    value = value.strip()

    try:
        parsed = urlsplit(value)

        if (
            parsed.scheme not in ("http", "https")
            or not parsed.hostname
            or parsed.username
            or parsed.password
        ):
            raise ValueError("Invalid website URL")

        _ = parsed.port

    except ValueError:
        raise ValueError(
            "Enter a valid HTTP or HTTPS website URL."
        )

    return value


class AuditRequest(BaseModel):
    url: str

    @field_validator("url")
    @classmethod
    def validate_url(cls, value):
        return validate_website_url(value)


class CompareRequest(BaseModel):
    website_a: str
    website_b: str

    @field_validator("website_a", "website_b")
    @classmethod
    def validate_urls(cls, value):
        return validate_website_url(value)


class PDFReportRequest(BaseModel):
    results: dict


def get_comparison_metrics(audit_data):
    """Extract important SEO metrics for comparison."""

    return {
        "title_length": audit_data.get("title_length", 0),
        "meta_description_length": audit_data.get(
            "meta_description_length", 0
        ),
        "h1_count": len(audit_data.get("h1_headings", [])),
        "internal_links_count": len(
            audit_data.get("internal_links", [])
        ),
        "external_links_count": len(
            audit_data.get("external_links", [])
        ),
        "image_count": len(audit_data.get("images", [])),
        "images_with_alt": sum(
            1 for image in audit_data.get("images", [])
            if image.get("has_alt")
        ),
        "images_without_alt": sum(
            1 for image in audit_data.get("images", [])
            if not image.get("has_alt")
        )
    }


@router.post("/audit")
def audit_website(request: AuditRequest):

    try:
        audit_data = fetch_page(request.url)

        scoring_result = calculate_seo_score(audit_data)

        ai_recommendations = generate_seo_recommendations(
            audit_data,
            scoring_result
        )

        return {
            "message": "Website audit completed successfully",
            "website": request.url,
            "status": "completed",
            "audit": audit_data,
            "seo_analysis": scoring_result,
            "ai_recommendations": ai_recommendations
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        print("AUDIT ERROR:", repr(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare")
def compare_websites(request: CompareRequest):

    try:
        audit_a = fetch_page(request.website_a)
        audit_b = fetch_page(request.website_b)

        seo_a = calculate_seo_score(audit_a)
        seo_b = calculate_seo_score(audit_b)

        score_a = seo_a.get("seo_score", 0)
        score_b = seo_b.get("seo_score", 0)

        metrics_a = get_comparison_metrics(audit_a)
        metrics_b = get_comparison_metrics(audit_b)

        if score_a > score_b:
            winner = request.website_a
            result = "Website A has a higher SEO score."

        elif score_b > score_a:
            winner = request.website_b
            result = "Website B has a higher SEO score."

        else:
            winner = "Tie"
            result = "Both websites have the same SEO score."

        metric_comparison = {}

        for metric in metrics_a:
            metric_comparison[metric] = {
                "website_a": metrics_a[metric],
                "website_b": metrics_b[metric]
            }

        try:
            ai_insights = generate_competitor_insights(
                request.website_a,
                request.website_b,
                metrics_a,
                metrics_b,
                score_a,
                score_b
            )

        except Exception as e:
            print("AI INSIGHTS ERROR:", repr(e))

            ai_insights = (
                "Gemini AI insights could not be generated. "
                "Please check your API configuration and try again."
            )

        return {
            "message": "Website comparison completed successfully",
            "status": "completed",
            "website_a": {
                "url": request.website_a,
                "seo_score": score_a,
                "max_score": seo_a.get("max_score", 100),
                "metrics": metrics_a
            },
            "website_b": {
                "url": request.website_b,
                "seo_score": score_b,
                "max_score": seo_b.get("max_score", 100),
                "metrics": metrics_b
            },
            "comparison": {
                "winner": winner,
                "result": result,
                "score_difference": abs(score_a - score_b),
                "metrics": metric_comparison
            },
            "ai_insights": ai_insights
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        print("COMPARISON ERROR:", repr(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/audit/pdf")
def download_audit_pdf(request: PDFReportRequest):

    try:
        results = request.results

        if not isinstance(results.get("audit"), dict):
            raise ValueError("Invalid audit data.")

        if not isinstance(results.get("seo_analysis"), dict):
            raise ValueError("Invalid SEO analysis data.")

        pdf_buffer = create_audit_pdf(results)

        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    'attachment; filename="SEO_Audit_Report.pdf"'
            }
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        print("PDF REPORT ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Could not generate PDF report."
        )
