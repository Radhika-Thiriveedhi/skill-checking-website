"""Unit tests for token generation, verification code formats, and email masking."""
from app.utils.token_generator import (
    generate_certificate_code,
    generate_reset_token,
    generate_verification_code,
    is_valid_verification_code_format,
    mask_email_for_display,
    verify_reset_token,
)


def test_codes_reset_tokens_and_masking(app):
    v_code = generate_verification_code("python")
    c_code = generate_certificate_code("sql")
    assert is_valid_verification_code_format(v_code) is True
    assert is_valid_verification_code_format(c_code) is True
    assert is_valid_verification_code_format("INVALID") is False
    assert mask_email_for_display("rohan@example.com") == "ro***@example.com"

    with app.app_context():
        tok = generate_reset_token("rohan@example.com")
        assert verify_reset_token(tok) == "rohan@example.com"
        assert verify_reset_token(tok + "tamper") is None
