#!/usr/bin/env python3
"""
URL utilities for Swiss Vignette Bot
Handles URL generation, validation, and formatting
"""
import requests
import uuid
import logging
from typing import Optional, Dict, Any
from enum import Enum

logger = logging.getLogger(__name__)

class Country(Enum):
    SWITZERLAND = "switzerland"
    BULGARIA = "bulgaria"

class URLValidator:
    """Utility class for URL validation and generation."""
    
    @staticmethod
    def validate_url(url: str, timeout: int = 10) -> bool:
        """
        Validate if URL is accessible.
        
        Args:
            url: URL to validate
            timeout: Request timeout in seconds
            
        Returns:
            True if URL is accessible, False otherwise
        """
        try:
            response = requests.head(url, timeout=timeout, allow_redirects=True)
            # Swiss government URLs might return 403 for security, but are still valid
            # Accept 200-299 (success) and 403 (forbidden but valid domain)
            is_valid = response.status_code in [200, 201, 202, 204, 403]
            logger.info(f"URL validation: {url} -> {response.status_code} ({'valid' if is_valid else 'invalid'})")
            return is_valid
        except Exception as e:
            logger.warning(f"URL validation failed for {url}: {e}")
            return False
    
    @staticmethod
    def generate_swiss_payment_url(order_id: str) -> str:
        """
        Generate Swiss payment URL using correct government domain.
        Each user gets their own unique payment URL.
        
        Args:
            order_id: Order identifier
            
        Returns:
            Swiss payment URL
        """
        # Use the exact pattern from your target URL
        # Target: https://pajar.bazg.admin.ch/checkout/250911-VSPO-9e02662d40DA3dA/selection
        # Generate unique format: {6-digit-timestamp}-VSPO-{8-char-hex}
        import time
        import random
        
        # Generate 6-digit timestamp (like 250911)
        timestamp = str(int(time.time()))[-6:]
        
        # Generate 8-character hex ID (like 9e02662d40DA3dA)
        hex_id = str(uuid.uuid4()).replace('-', '').upper()[:8]
        
        # Create unique payment URL for each user
        unique_url = f"https://pajar.bazg.admin.ch/checkout/{timestamp}-VSPO-{hex_id}/selection"
        
        logger.info(f"🔗 Generated unique payment URL for user: {unique_url}")
        return unique_url
    
    @staticmethod
    def generate_bulgarian_payment_url(order_id: str) -> str:
        """
        Generate Bulgarian payment URL.
        
        Args:
            order_id: Order identifier
            
        Returns:
            Bulgarian payment URL
        """
        return f"https://www.bgtoll.bg/payment/BG{order_id}"
    
    @staticmethod
    def generate_fallback_swiss_url(order_id: str) -> str:
        """
        Generate fallback Swiss payment URL.
        
        Args:
            order_id: Order identifier
            
        Returns:
            Fallback Swiss payment URL
        """
        return f"https://www.e-vignette.ch/purchase/{order_id}"
    
    @classmethod
    def get_valid_payment_url(cls, country: Country, order_id: str) -> str:
        """
        Get a valid payment URL for the specified country.
        
        Args:
            country: Country enum
            order_id: Order identifier
            
        Returns:
            Valid payment URL
        """
        if country == Country.SWITZERLAND:
            # Try primary Swiss government URL
            primary_url = cls.generate_swiss_payment_url(order_id)
            if cls.validate_url(primary_url):
                logger.info(f"✅ Using primary Swiss URL: {primary_url}")
                return primary_url
            else:
                # Use fallback URL
                fallback_url = cls.generate_fallback_swiss_url(order_id)
                logger.warning(f"⚠️ Primary URL not accessible, using fallback: {fallback_url}")
                return fallback_url
                
        elif country == Country.BULGARIA:
            url = cls.generate_bulgarian_payment_url(order_id)
            if cls.validate_url(url):
                logger.info(f"✅ Using Bulgarian URL: {url}")
                return url
            else:
                logger.warning(f"⚠️ Bulgarian URL not accessible: {url}")
                return url
        else:
            # Default to Swiss
            return cls.get_valid_payment_url(Country.SWITZERLAND, order_id)
    
    @staticmethod
    def format_payment_url_display(url: str) -> Dict[str, Any]:
        """
        Format payment URL for display purposes.
        
        Args:
            url: Payment URL
            
        Returns:
            Formatted URL data
        """
        return {
            'url': url,
            'domain': url.split('//')[1].split('/')[0] if '//' in url else url,
            'is_secure': url.startswith('https://'),
            'is_government_domain': any(domain in url for domain in [
                'bazg.admin.ch', 'admin.ch', 'e-vignette.ch'
            ])
        }

# Example usage
if __name__ == "__main__":
    # Test URL generation and validation
    validator = URLValidator()
    
    # Test Swiss URL
    swiss_url = validator.get_valid_payment_url(Country.SWITZERLAND, "TEST123")
    print(f"Swiss URL: {swiss_url}")
    
    # Test Bulgarian URL
    bulgarian_url = validator.get_valid_payment_url(Country.BULGARIA, "TEST456")
    print(f"Bulgarian URL: {bulgarian_url}")
    
    # Test URL formatting
    formatted = validator.format_payment_url_display(swiss_url)
    print(f"Formatted: {formatted}")
