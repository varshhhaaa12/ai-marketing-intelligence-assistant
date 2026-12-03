
import pytest
from pydantic import ValidationError
from app.api.routes import AuditRequest, CompareRequest


def test_valid_website_url():
    request = AuditRequest(url="https://example.com")
    assert request.url == "https://example.com"


def test_valid_http_url():
    request = AuditRequest(url="http://example.com")
    assert request.url == "http://example.com"


def test_invalid_url_without_scheme():
    with pytest.raises(ValidationError):
        AuditRequest(url="example.com")


def test_invalid_url_with_unsupported_scheme():
    with pytest.raises(ValidationError):
        AuditRequest(url="ftp://example.com")


def test_compare_request_with_same_urls_is_accepted():
    request = CompareRequest(
        website_a="https://example.com",
        website_b="https://example.com"
    )
    assert request.website_a == request.website_b


def test_empty_url():
    with pytest.raises(ValidationError):
        AuditRequest(url="")


def test_url_without_hostname():
    with pytest.raises(ValidationError):
        AuditRequest(url="https://")


def test_url_with_credentials_is_rejected():
    with pytest.raises(ValidationError):
        AuditRequest(url="https://user:password@example.com")


def test_invalid_port_is_rejected():
    with pytest.raises(ValidationError):
        AuditRequest(url="https://example.com:invalid")


def test_url_with_surrounding_spaces():
    request = AuditRequest(url="  https://example.com  ")
    assert request.url == "https://example.com"
