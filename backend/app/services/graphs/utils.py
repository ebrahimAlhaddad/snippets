"""Utility functions for extracting structured payload blocks."""

import re
from app.logger import logger

def extract_payloads(ai_output: str) -> dict:
    """Extract payload blocks from model output."""
    logger.info("Extracting payloads from model output")
    payloads = {}
    payload_b_match = re.search(r"%%PAYLOAD_B_START%%(.*?)%%PAYLOAD_B_END%%", ai_output, re.DOTALL)
    if payload_b_match:
       ### implementation sanitized for privacy ###

    payload_a_match = re.search(r"%%PAYLOAD_A_START%%(.*?)%%PAYLOAD_A_END%%", ai_output, re.DOTALL)
    if payload_a_match:
        ### implementation sanitized for privacy ###

    return payloads